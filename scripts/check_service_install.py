"""Check real installed service wheels, forms, IDs and credential-free graphs.

Run after pip installation, outside src/; never submits or queries an API.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from importlib.metadata import distribution, distributions, version
from pathlib import Path

from lfx.custom.utils import create_component_template
from lfx.extension.discovery import discover_installed_extensions
from lfx.extension.loader import load_installed_extensions
from lfx.graph import Graph
from service_packages import SERVICE_ROUTES, SERVICES

# These projects first shipped with the rewritten standalone example format.
CURRENT_EXAMPLE_SERVICES = frozenset(
    {"veo", "google-search", "midjourney", "seedream", "wan", "hailuo"}
)


def main() -> None:
    """Fail on extra service registration, namespace collision or stale examples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--services", nargs="*", choices=SERVICES, default=[])
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    expected = {f"lfx-acedatacloud-{slug}" for slug in args.services}
    if args.aggregate:
        expected.add("lfx-acedatacloud")
    installed = [
        dist
        for dist in distributions()
        if dist.metadata["Name"].startswith("lfx-acedatacloud")
    ]
    assert {dist.metadata["Name"] for dist in installed} == expected
    records, errors = discover_installed_extensions(installed)
    assert not errors, errors
    assert {record.extension_id for record in records} == expected
    results = load_installed_extensions(installed)
    assert len(results) == len(expected)
    assert all(result.ok for result in results), results
    components = [component for result in results for component in result.components]
    ids = [component.namespaced_id for component in components]
    assert len(ids) == len(set(ids)), ids
    bundles = [result.bundle for result in results]
    assert len(bundles) == len(set(bundles)), bundles
    provider_ids = [
        provider.provider_id
        for record in records
        for provider in record.manifest.manifest.providers
    ]
    assert provider_ids == (["acedatacloud"] if args.aggregate else [])
    forms = []
    templates = {}
    for component in components:
        template, _ = create_component_template(component_extractor=component.klass())
        assert template.get("outputs")
        templates[component.namespaced_id] = template
        forms.append({"id": component.namespaced_id, "label": template["display_name"]})
    expected_form_count = sum(
        1 + bool(SERVICE_ROUTES[slug][1]) for slug in args.services
    )
    if args.aggregate and any(
        record.extension_id == "lfx-acedatacloud" and record.manifest.manifest.bundles
        for record in records
    ):
        # Use the contract from the installed aggregate, including when testing an older public wheel.
        from lfx_acedatacloud.specs import SERVICES as installed_services

        expected_form_count += sum(
            1 + bool(spec.task_path) for spec in installed_services.values()
        )
    # Older published wheels predate the optional asset component.
    expected_form_count += sum(
        form["label"] == "ACE Music Assets by Ace Data Cloud" for form in forms
    )
    assert len(forms) == expected_form_count
    flows = []
    sources = {}
    for slug in args.services:
        key, _, _ = SERVICES[slug]
        has_task = bool(SERVICE_ROUTES[slug][1])
        module = f"lfx_acedatacloud_{key}"
        dist = distribution(f"lfx-acedatacloud-{slug}")
        root = Path(dist.locate_file(module)).resolve()
        assert "site-packages" in root.parts, root
        source = json.loads(dist.read_text("direct_url.json") or "{}")
        assert not source.get("dir_info", {}).get("editable")
        sources[dist.metadata["Name"]] = source
        manifest = json.loads((root / "extension.json").read_text())
        assert "providers" not in manifest
        component_files = list((root / "components/acedatacloud").glob("*.py"))
        expected_files = {
            "__init__",
            key,
        }
        examples = {f"{key}.json"}
        if has_task:
            expected_files.add(f"{key}_task")
            examples.add(f"retrieve_only/{key}.json")
        if key == "acemusic" and any(
            form["id"].startswith("ext:ace_acemusic:")
            and form["label"] == "ACE Music Assets by Ace Data Cloud"
            for form in forms
        ):
            expected_files.add("acemusic_assets")
        assert {path.stem for path in component_files} == expected_files
        assert not (root / "provider.py").exists()
        example_root = root / "examples"
        assert {
            path.relative_to(example_root).as_posix()
            for path in example_root.rglob("*.json")
        } == examples
        bundle_ids = {
            form["id"] for form in forms if form["id"].startswith(f"ext:ace_{key}:")
        }
        assert len(bundle_ids) == len(expected_files) - 1
        for relative in sorted(examples):
            path = example_root / relative
            payload = json.loads(path.read_text())
            assert "ext:ace_data_cloud:" not in path.read_text()
            if slug in CURRENT_EXAMPLE_SERVICES:
                assert "id" not in payload
            for node in payload["data"]["nodes"]:
                form = node["data"]["node"]
                if node["data"]["type"].startswith("ext:ace_"):
                    assert node["data"]["type"] in bundle_ids
                    assert form["bundle"] == f"ace_{key}"
                    assert form["extension"] == dist.metadata["Name"]
                    assert form["namespaced_id"] == node["data"]["type"]
                    if slug in CURRENT_EXAMPLE_SERVICES:
                        assert form["extension_version"] == dist.version
                        assert form["metadata"]["module"].startswith(
                            f"_lfx_ext.official.ace_{key}."
                        )
                        template = templates[node["data"]["type"]]
                        for field in ("display_name", "icon", "documentation"):
                            assert form[field] == template[field]
                        code = form["template"]["code"]["value"]
                        assert (
                            form["metadata"]["code_hash"]
                            == hashlib.sha256(code.encode()).hexdigest()[:12]
                        )
                key_field = form["template"].get("api_key")
                assert not key_field or not key_field.get("value")
            graph = Graph.from_payload(payload, emit_extension_events=False)
            assert len(graph.vertices) == len(payload["data"]["nodes"])
            flows.append({"package": dist.metadata["Name"], "file": relative})
    evidence = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "lfx_version": version("lfx"),
        "packages": {name: version(name) for name in sorted(expected)},
        "sources": sources,
        "forms": forms,
        "flows": flows,
        "provider_ids": provider_ids,
        "paid_calls": 0,
        "boundary": "Real pip installation and LFX startup discovery, forms and graph parsing; no browser, API or billing.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"{len(expected)} packages: {len(forms)} forms, {len(flows)} no-key graphs")


if __name__ == "__main__":
    main()
