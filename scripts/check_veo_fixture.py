"""Exercise the installed Veo extension in LFX without network requests."""

from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime, timezone
from importlib import import_module
from importlib.metadata import distribution, version
from pathlib import Path
from unittest.mock import patch

from lfx.custom.utils import create_component_template
from lfx.extension.loader import load_installed_extensions
from lfx.graph import Graph


async def verify() -> dict:
    dist = distribution("lfx-acedatacloud-veo")
    loaded = load_installed_extensions([dist])
    assert len(loaded) == 1 and loaded[0].ok
    classes = {item.class_name: item.klass for item in loaded[0].components}
    assert set(classes) == {"VeoGenerateComponent", "VeoRetrieveTaskComponent"}
    form, _ = create_component_template(
        component_extractor=classes["VeoGenerateComponent"]()
    )
    assert {"action", "image_urls"} <= set(form["field_order"])
    assert form["template"]["image_urls"]["list"] is True
    base = import_module("lfx_acedatacloud_veo.components.base")
    example_path = Path(dist.locate_file("lfx_acedatacloud_veo/examples/veo.json"))
    legacy_path = (
        Path(__file__).resolve().parents[1]
        / "tests/fixtures/veo-standalone-v0.1.7.json"
    )
    checks = []

    for mode in ("legacy", "text2video", "image2video", "ingredients2video"):
        flow = json.loads(
            (legacy_path if mode == "legacy" else example_path).read_text()
        )
        for node in flow["data"]["nodes"]:
            template = node["data"]["node"]["template"]
            field = template.get("api_key")
            if field:
                assert not field.get("value")
                field["value"] = "fixture-only"
                field["load_from_db"] = False
            if "action" in template:
                template["action"]["value"] = mode
                if mode in {"image2video", "ingredients2video"}:
                    template["prompt"]["value"] = ""
                    template["image_urls"]["value"] = [
                        "https://example.org/first.png",
                        "https://example.org/second.png",
                    ]
        calls = []

        async def transport(
            route: str,
            key: str,
            body: dict,
            *,
            _mode: str = mode,
            _calls: list = calls,
            **_: object,
        ) -> dict:
            assert key == "fixture-only"
            _calls.append((route, body.copy()))
            if route == "/veo/videos":
                expected_action = "text2video" if _mode == "legacy" else _mode
                assert body["action"] == expected_action
                assert body["async"] is True
                if _mode in {"image2video", "ingredients2video"}:
                    assert body["image_urls"] == [
                        "https://example.org/first.png",
                        "https://example.org/second.png",
                    ]
                    assert "prompt" not in body
                if _mode == "ingredients2video":
                    assert body["model"] == "veo31-fast-ingredients"
                return {"success": True, "task_id": "fixture-task"}
            assert route == "/veo/tasks"
            assert body == {"action": "retrieve", "id": "fixture-task"}
            return {
                "id": "fixture-task",
                "finished_at": 1,
                "response": {
                    "success": True,
                    "data": [
                        {
                            "state": "succeeded",
                            "video_url": "https://example.org/veo.mp4",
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
            result = await graph.arun(inputs=[{}], fallback_to_env_vars=False)
        assert [route for route, _ in calls] == ["/veo/videos", "/veo/tasks"]
        assert "https://example.org/veo.mp4" in str(result)
        assert '"status": "succeeded"' in str(result)
        checks.append(f"{mode}: one submission and original-task lookup")

    sync_calls = []

    async def synchronous_transport(
        route: str, key: str, body: dict, **_: object
    ) -> dict:
        assert (
            route == "/veo/videos" and key == "fixture-only" and body["async"] is False
        )
        sync_calls.append((route, body.copy()))
        return {
            "success": True,
            "task_id": "fixture-task",
            "finished_at": 1,
            "data": [],
        }

    generator = classes["VeoGenerateComponent"]()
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
    checks.append("synchronous terminal response without a video is incomplete")

    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "lfx_version": version("lfx"),
        "package": dist.metadata["Name"],
        "package_version": dist.version,
        "source": json.loads(dist.read_text("direct_url.json") or "{}"),
        "checks": checks,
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
    print(f"LFX {evidence['lfx_version']}: installed Veo graphs and fixtures passed")


if __name__ == "__main__":
    main()
