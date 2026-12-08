"""Convert a saved legacy Ace canvas flow to independently installed service nodes."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import tempfile
from importlib import metadata
from pathlib import Path

LEGACY = "ext:ace_data_cloud:"
# Each entry owns the old class names listed here; PyPI names and bundle IDs may differ.
SERVICES = {
    "AceMusicGenerateComponent": "lfx-acedatacloud-acemusic",
    "AceMusicAssetsComponent": "lfx-acedatacloud-acemusic",
    "AceMusicRetrieveTaskComponent": "lfx-acedatacloud-acemusic",
    "FaceTransformComponent": "lfx-acedatacloud-face-transform",
    "FishAudioGenerateComponent": "lfx-acedatacloud-fish-audio",
    "FishAudioRetrieveTaskComponent": "lfx-acedatacloud-fish-audio",
    "FluxGenerateComponent": "lfx-acedatacloud-flux",
    "FluxRetrieveTaskComponent": "lfx-acedatacloud-flux",
    "GoogleSearchComponent": "lfx-acedatacloud-google-search",
    "GPTImageGenerateComponent": "lfx-acedatacloud-gpt-image",
    "GPTImageRetrieveTaskComponent": "lfx-acedatacloud-gpt-image",
    "GrokVideoGenerateComponent": "lfx-acedatacloud-grok-video",
    "GrokVideoRetrieveTaskComponent": "lfx-acedatacloud-grok-video",
    "HailuoGenerateComponent": "lfx-acedatacloud-hailuo",
    "HailuoRetrieveTaskComponent": "lfx-acedatacloud-hailuo",
    "HappyHorseGenerateComponent": "lfx-acedatacloud-happyhorse",
    "HappyHorseRetrieveTaskComponent": "lfx-acedatacloud-happyhorse",
    "KlingGenerateComponent": "lfx-acedatacloud-kling",
    "KlingRetrieveTaskComponent": "lfx-acedatacloud-kling",
    "MidjourneyGenerateComponent": "lfx-acedatacloud-midjourney",
    "MidjourneyRetrieveTaskComponent": "lfx-acedatacloud-midjourney",
    "MiniMaxH3GenerateComponent": "lfx-acedatacloud-minimax-h3",
    "MiniMaxH3RetrieveTaskComponent": "lfx-acedatacloud-minimax-h3",
    "NanoBananaGenerateComponent": "lfx-acedatacloud-nano-banana",
    "NanoBananaRetrieveTaskComponent": "lfx-acedatacloud-nano-banana",
    "QwenImageGenerateComponent": "lfx-acedatacloud-qwen-image",
    "QwenImageRetrieveTaskComponent": "lfx-acedatacloud-qwen-image",
    "SeedanceGenerateComponent": "lfx-acedatacloud-seedance",
    "SeedanceRetrieveTaskComponent": "lfx-acedatacloud-seedance",
    "SeedreamGenerateComponent": "lfx-acedatacloud-seedream",
    "SeedreamRetrieveTaskComponent": "lfx-acedatacloud-seedream",
    "SunoGenerateComponent": "lfx-acedatacloud-suno",
    "SunoRetrieveTaskComponent": "lfx-acedatacloud-suno",
    "VeoGenerateComponent": "lfx-acedatacloud-veo",
    "VeoRetrieveTaskComponent": "lfx-acedatacloud-veo",
    "WanGenerateComponent": "lfx-acedatacloud-wan",
    "WanRetrieveTaskComponent": "lfx-acedatacloud-wan",
}


def _graphs(flow):
    if isinstance(flow, dict) and isinstance(flow.get("flows"), list):
        yield from _graphs(flow["flows"])
        return
    if isinstance(flow, list):
        for item in flow:
            yield from _graphs(item)
        return
    graph = flow.get("data", flow) if isinstance(flow, dict) else None
    if (
        not isinstance(graph, dict)
        or not isinstance(graph.get("nodes"), list)
        or not isinstance(graph.get("edges"), list)
    ):
        raise TypeError("Expected an exported Langflow graph with nodes and edges.")
    yield graph
    for node in graph["nodes"]:
        nested = node.get("data", {}).get("node", {}).get("flow")
        if nested:
            yield from _graphs(nested)


def _legacy_class(data):
    kind = data.get("type", "")
    if not isinstance(kind, str) or not kind.startswith(LEGACY):
        return None
    cls, slot, suffix = kind[len(LEGACY) :].partition("@")
    if not slot or suffix != "official" or cls not in SERVICES:
        raise ValueError(
            f"Unsupported aggregate node type: {kind}. Keep its original environment."
        )
    return cls


def required_packages(flow):
    return sorted(
        {
            SERVICES[cls]
            for graph in _graphs(flow)
            for node in graph["nodes"]
            if (cls := _legacy_class(node.get("data", {})))
        }
    )


def _targets(packages):
    # Inspect installed distribution metadata and component sources, never evaluate exported code.
    out = {}
    for name in packages:
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            raise ValueError(
                f"Install {name} in this environment and rerun the converter."
            ) from None
        manifests = [file for file in dist.files or () if file.name == "extension.json"]
        if len(manifests) != 1:
            raise ValueError(
                f"Expected one installed manifest for {name}. Use its published wheel."
            )
        rel = manifests[0]
        root = Path(dist.locate_file(rel)).parent
        manifest = json.loads((root / "extension.json").read_text(encoding="utf-8"))
        (bundle,) = manifest["bundles"]
        if manifest["id"] != name:
            raise ValueError(f"Unexpected extension identity for {name}.")
        module = ".".join(rel.parent.parts)
        folder = root / bundle["path"]
        for source in folder.glob("*.py"):
            for definition in ast.parse(source.read_text(encoding="utf-8")).body:
                if (
                    isinstance(definition, ast.ClassDef)
                    and SERVICES.get(definition.name) == name
                ):
                    out[definition.name] = (
                        name,
                        bundle["name"],
                        module,
                        dist.version,
                        source.stem,
                    )
    return out


def _imports(code, module):
    # Only replace the root of real Python import expressions; keep custom code, comments and literal user text.
    tree = ast.parse(code)
    lines = code.encode("utf-8").splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    offsets = []
    for item in ast.walk(tree):
        if (
            isinstance(item, ast.ImportFrom)
            and (item.module or "").split(".")[0] == "lfx_acedatacloud"
            and not item.level
        ):
            begin = starts[item.lineno - 1] + item.col_offset
            end = starts[item.names[0].lineno - 1] + item.names[0].col_offset
            offsets.append(code.encode("utf-8").index(b"lfx_acedatacloud", begin, end))
        elif isinstance(item, ast.Import):
            for alias in item.names:
                if alias.name.split(".")[0] == "lfx_acedatacloud":
                    if not alias.asname:
                        raise ValueError(
                            "A custom unaliased import uses the old namespace. Migrate that node manually or use [legacy]."
                        )
                    offsets.append(starts[alias.lineno - 1] + alias.col_offset)
    raw = code.encode("utf-8")
    for at in sorted(offsets, reverse=True):
        raw = raw[:at] + module.encode() + raw[at + len(b"lfx_acedatacloud") :]
    return raw.decode()


def _handle(value, types):
    if isinstance(value, dict):
        for k in ("dataType", "type"):
            if value.get(k) in types:
                value[k] = types[value[k]]
    elif isinstance(value, str):
        # Langflow serializes these fields using JSON with œ in place of double quotes.
        sep = "œ" if "œ" in value else '"'
        for old, new in types.items():
            for key in ("dataType", "type"):
                pattern = rf"({sep}{key}{sep}\s*:\s*{sep}){re.escape(old)}({sep})"
                value = re.sub(pattern, rf"\g<1>{new}\g<2>", value)
    return value


def migrate(flow):
    targets = _targets(required_packages(flow))
    for graph in _graphs(flow):
        types = {}
        for node in graph["nodes"]:
            data = node["data"]
            cls = _legacy_class(data)
            if cls is None:
                continue
            if cls not in targets:
                raise ValueError(f"Installed service does not register {cls}.")
            name, bundle, module, version, stem = targets[cls]
            old = data["type"]
            new = f"ext:{bundle}:{cls}@official"
            types[old] = new
            form = data["node"]
            form.update(
                bundle=bundle,
                extension=name,
                extension_version=version,
                namespaced_id=new,
            )
            data["type"] = new
            meta = form.setdefault("metadata", {})
            meta["module"] = f"_lfx_ext.official.{bundle}.{stem}"
            code_field = form["template"].get("code")
            if code_field and isinstance(code_field.get("value"), str):
                code = _imports(code_field["value"], module)
                code_field["value"] = code
                meta["code_hash"] = hashlib.sha256(code.encode()).hexdigest()[:12]
            for dep in meta.get("dependencies", {}).get("dependencies", []):
                if dep.get("name") in ("lfx_acedatacloud", "lfx-acedatacloud"):
                    dep.update(name=module, version=version)
        # Vertex IDs are opaque instance identities. Keep them, edge endpoints and all group proxies unchanged.
        for edge in graph["edges"]:
            for holder in (edge, edge.get("data", {})):
                for k in ("sourceHandle", "targetHandle"):
                    if k in holder:
                        holder[k] = _handle(holder[k], types)
    return flow


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--list",
        action="store_true",
        help="List the standalone packages required by this export.",
    )
    mode.add_argument(
        "--output", type=Path, help="Write the converted flow to a new file."
    )
    args = parser.parse_args()
    try:
        flow = json.loads(args.input.read_text(encoding="utf-8"))
        if args.list:
            print("\n".join(required_packages(flow)))
            return
        payload = json.dumps(migrate(flow), ensure_ascii=False, indent=2) + "\n"
        with tempfile.NamedTemporaryFile(
            dir=args.output.parent, mode="w", encoding="utf-8"
        ) as temp:
            temp.write(payload)
            temp.flush()
            os.link(temp.name, args.output)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as exc:
        parser.exit(2, f"Migration failed: {exc}\n")
