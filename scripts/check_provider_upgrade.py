"""Verify published or candidate wheels against the pre-1.0 saved flows."""

import argparse
import asyncio
import json
from importlib import metadata
from pathlib import Path
from unittest.mock import patch

from lfx.extension.discovery import discover_installed_extensions
from lfx.extension.loader import load_installed_extensions
from lfx.graph import Graph

ROOT = Path(__file__).resolve().parents[1]
MAIN = "lfx-acedatacloud"


async def run_suno(flow, namespace):
    routes = []
    for node in flow["data"]["nodes"]:
        template = node["data"]["node"]["template"]
        if "api_key" in template:
            template["api_key"].update(value="fixture-key", load_from_db=False)

    async def respond(route, key, body, **kwargs):
        assert key == "fixture-key"
        routes.append(route)
        if route == "/suno/audios":
            return {"task_id": "fixture-track"}
        assert route == "/suno/tasks" and body["id"] == "fixture-track"
        return {
            "id": "fixture-track",
            "status": "succeeded",
            "response": {"data": [{"audio_url": "https://example.org/fixture.mp3"}]},
        }

    graph = Graph.from_payload(flow, emit_extension_events=False)
    with (
        patch(namespace + ".components.base.post_json", respond),
        patch(
            "httpx.AsyncClient.post", side_effect=AssertionError("unexpected HTTP call")
        ),
    ):
        result = await graph.arun(inputs=[{}], fallback_to_env_vars=False)
    assert routes == ["/suno/audios", "/suno/tasks"], routes
    assert "https://example.org/fixture.mp3" in str(result)


def verify(mode):
    main = metadata.distribution(MAIN)
    wheels = [main]
    expected_nodes = 37 if mode in {"old", "legacy", "migrated"} else 0
    examples = sorted((ROOT / "examples").rglob("*.json"))
    if mode == "old":
        assert main.version == "0.1.11"
    else:
        from lfx_acedatacloud.migrate import SERVICES, _targets, migrate

        assert main.version.split(".")[0] == "1"
        assert not any(
            p.parts[:2] == ("lfx_acedatacloud", "components") for p in main.files
        )
        if mode == "legacy":
            compat = metadata.distribution(MAIN + "-legacy")
            wheels.append(compat)
            runtime = lambda d: {
                p
                for p in d.files
                if p.suffix != ".pyc" and p.parts[0] == "lfx_acedatacloud"
            }
            assert runtime(main).isdisjoint(runtime(compat))
        else:
            assert not Path(
                main.locate_file("lfx_acedatacloud/components/base.py")
            ).exists()
        if mode == "migrated":
            packages = sorted(set(SERVICES.values()))
            assert len(packages) == 19 and set(_targets(packages)) == set(SERVICES)
            wheels.extend(metadata.distribution(n) for n in packages)
    records, errors = discover_installed_extensions(wheels)
    assert not errors and len(records) == len(wheels), errors
    providers = [p.provider_id for r in records for p in r.manifest.manifest.providers]
    assert providers == ["acedatacloud"]
    results = load_installed_extensions(wheels)
    assert len(results) == len(wheels) and all(r.ok for r in results), results
    node_ids = {c.namespaced_id for r in results for c in r.components}
    assert len(node_ids) == expected_nodes, node_ids
    for path in examples:
        if mode == "provider" and path.name != "chat_model.json":
            continue
        flow = json.loads(path.read_text())
        if mode == "migrated":
            flow = migrate(flow)
        for node in flow["data"]["nodes"]:
            kind = node["data"]["type"]
            if kind.startswith("ext:ace_"):
                assert kind in node_ids, kind
        graph = Graph.from_payload(flow, emit_extension_events=False)
        assert len(graph.vertices) == len(flow["data"]["nodes"])
        assert len(graph.edges) == len(flow["data"]["edges"])
        if path == ROOT / "examples/suno.json":
            namespace = (
                "lfx_acedatacloud_suno" if mode == "migrated" else "lfx_acedatacloud"
            )
            asyncio.run(run_suno(flow, namespace))
    print(
        f"{mode}: {len(providers)} provider, {len(node_ids)} nodes, "
        f"{1 if mode == 'provider' else len(examples)} example graphs"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["old", "provider", "legacy", "migrated"])
    verify(parser.parse_args().mode)
