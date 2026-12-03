"""Run the installed Hailuo package in LFX using a local transport fixture."""

from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime, timezone
from importlib import import_module
from importlib.metadata import distribution, version
from pathlib import Path
from unittest.mock import patch

from lfx.extension.loader import load_installed_extensions
from lfx.graph import Graph


async def verify() -> dict:
    """Execute the packaged graph and check its original-task boundaries."""
    dist = distribution("lfx-acedatacloud-hailuo")
    results = load_installed_extensions([dist])
    assert len(results) == 1 and results[0].ok
    classes = {item.class_name: item.klass for item in results[0].components}
    assert set(classes) == {"HailuoGenerateComponent", "HailuoRetrieveTaskComponent"}
    base = import_module("lfx_acedatacloud_hailuo.components.base")
    client = import_module("lfx_acedatacloud_hailuo.client")
    path = Path(dist.locate_file("lfx_acedatacloud_hailuo/examples/hailuo.json"))
    flow = json.loads(path.read_text())
    for node in flow["data"]["nodes"]:
        field = node["data"]["node"]["template"].get("api_key")
        if field:
            assert not field.get("value")
            # Fixture-only credential is injected in memory, never into the wheel.
            field["value"] = "fixture-only"
            field["load_from_db"] = False
    calls = []

    async def transport(route: str, key: str, body: dict, **_: object) -> dict:
        assert key == "fixture-only"
        calls.append((route, body.copy()))
        if route == "/hailuo/videos":
            assert body == {
                "action": "generate",
                "prompt": "A paper bird glides across a quiet lake at sunrise.",
                "model": "minimax-t2v",
                "async": True,
            }
            return {"success": True, "task_id": "fixture-task"}
        assert route == "/hailuo/tasks"
        assert body == {"action": "retrieve", "id": "fixture-task"}
        return {
            "id": "fixture-task",
            "finished_at": 1,
            "response": {
                "success": True,
                "data": [
                    {
                        "state": "succeeded",
                        "video_url": "https://example.org/hailuo.mp4",
                    }
                ],
            },
        }

    graph = Graph.from_payload(flow, emit_extension_events=False)
    with (
        patch.object(base, "post_json", transport),
        patch(
            "httpx.AsyncClient.post",
            side_effect=AssertionError("Unexpected network request"),
        ),
    ):
        graph_result = await graph.arun(inputs=[{}], fallback_to_env_vars=False)
    assert len(calls) == 2
    assert [route for route, _ in calls] == ["/hailuo/videos", "/hailuo/tasks"]
    assert "https://example.org/hailuo.mp4" in str(graph_result)
    assert '"status": "succeeded"' in str(graph_result)

    pending = client.normalize(
        {
            "id": "fixture-task",
            "finished_at": None,
            "response": {
                "success": True,
                "data": [{"video_url": "https://example.org/preview.mp4"}],
            },
        },
        service="hailuo",
        retrieved=True,
        requested_task_id="fixture-task",
    )
    assert pending["status"] == "pending" and not pending["media_urls"]
    assert "preview.mp4" not in str(pending["result"])
    incomplete = client.normalize(
        {
            "id": "fixture-task",
            "finished_at": 1,
            "response": {"success": True, "data": []},
        },
        service="hailuo",
        retrieved=True,
        requested_task_id="fixture-task",
    )
    assert incomplete["status"] == "incomplete" and not incomplete["success"]
    try:
        client.normalize(
            {
                "id": "different-task",
                "finished_at": 1,
                "response": {"video_url": "https://example.org/other.mp4"},
            },
            service="hailuo",
            retrieved=True,
            requested_task_id="fixture-task",
        )
    except client.AceAPIError:
        pass
    else:
        raise AssertionError("A different task ID was accepted")
    slow_calls = []
    cancelled = []

    async def slow_read(route: str, key: str, body: dict, **_: object) -> dict:
        slow_calls.append((route, body.copy()))
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.append(True)
        return {}

    reader = classes["HailuoRetrieveTaskComponent"]()
    reader.api_key = "fixture-only"
    reader.task_id = "fixture-task"
    reader.wait_seconds = 1
    with patch.object(base, "post_json", slow_read):
        timed = await asyncio.wait_for(reader.run(), timeout=2)
    assert timed.data["status"] == "pending" and timed.data["task_id"] == "fixture-task"
    assert slow_calls == [
        ("/hailuo/tasks", {"action": "retrieve", "id": "fixture-task"})
    ]
    assert cancelled == [True]
    sync_calls = []

    async def synchronous_transport(
        route: str, key: str, body: dict, **_: object
    ) -> dict:
        assert (
            route == "/hailuo/videos"
            and key == "fixture-only"
            and body["async"] is False
        )
        sync_calls.append((route, body.copy()))
        return {
            "success": True,
            "task_id": "fixture-task",
            "finished_at": 1,
            "data": [],
        }

    generator = classes["HailuoGenerateComponent"]()
    generator.api_key = "fixture-only"
    generator.prompt = "A paper bird"
    generator.extra_parameters = {"async": False}
    with (
        patch.object(base, "post_json", synchronous_transport),
        patch(
            "httpx.AsyncClient.post",
            side_effect=AssertionError("Unexpected network request"),
        ),
    ):
        synchronous = (await generator.run()).data
    assert synchronous["status"] == "incomplete" and not synchronous["success"]
    assert synchronous["task_id"] == "fixture-task" and len(sync_calls) == 1
    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "lfx_version": version("lfx"),
        "package": dist.metadata["Name"],
        "package_version": dist.version,
        "source": json.loads(dist.read_text("direct_url.json") or "{}"),
        "checks": [
            "installed extension and packaged graph",
            "one generate and same-task retrieve",
            "pending preview hidden",
            "empty terminal result is incomplete",
            "different task ID rejected",
            "wait deadline cancels a slow read",
            "synchronous terminal response without a video is incomplete",
        ],
        "fixture_requests": [route for route, _ in calls],
        "production_requests": 0,
        "paid_calls": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence = asyncio.run(verify())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"LFX {evidence['lfx_version']}: installed Hailuo graph and fixture passed")


if __name__ == "__main__":
    main()
