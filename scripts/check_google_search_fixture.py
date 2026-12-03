"""Exercise the installed Google Search extension in LFX without network calls."""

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
    dist = distribution("lfx-acedatacloud-google-search")
    loaded = load_installed_extensions([dist])
    assert len(loaded) == 1 and loaded[0].ok
    classes = {item.class_name: item.klass for item in loaded[0].components}
    assert set(classes) == {"GoogleSearchComponent"}
    form, _ = create_component_template(
        component_extractor=classes["GoogleSearchComponent"]()
    )
    assert form["icon"] == "Search"
    assert {"query", "type", "number", "page"} <= set(form["field_order"])
    base = import_module("lfx_acedatacloud_google_search.components.base")
    path = Path(
        dist.locate_file("lfx_acedatacloud_google_search/examples/google_search.json")
    )
    modes = {
        "search": ("organic", {"range": "qdr:w"}),
        "images": ("images", {"image_size": "4mp"}),
        "news": ("news", {"range": "d"}),
        "maps": ("maps", {}),
        "places": ("places", {}),
        "videos": ("videos", {}),
    }
    checks = []
    for mode, (response_key, filters) in modes.items():
        flow = json.loads(path.read_text())
        template = flow["data"]["nodes"][0]["data"]["node"]["template"]
        assert not template["api_key"].get("value")
        template["api_key"]["value"] = "fixture-only"
        template["api_key"]["load_from_db"] = False
        template["type"]["value"] = mode
        template["extra_parameters"]["value"] = filters
        calls = []

        async def transport(
            route: str,
            key: str,
            body: dict,
            *,
            _mode: str = mode,
            _response_key: str = response_key,
            _filters: dict = filters,
            _calls: list = calls,
            **_: object,
        ) -> dict:
            assert route == "/serp/google" and key == "fixture-only"
            _calls.append((route, body.copy()))
            assert body["type"] == _mode and body["query"] == "Ace Data Cloud Langflow"
            assert body["number"] == 3 and body["page"] == 1
            assert all(body[k] == v for k, v in _filters.items())
            return {
                _response_key: [
                    {
                        "title": "Fixture search result",
                        "link": "https://example.org/result",
                    }
                ]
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
        assert len(calls) == 1 and calls[0][0] == "/serp/google"
        assert "Fixture search result" in str(result)
        assert '"status": "succeeded"' in str(result)
        checks.append(f"{mode}: one synchronous request and result")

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
    print(
        f"LFX {evidence['lfx_version']}: installed Google Search fixture graphs passed"
    )


if __name__ == "__main__":
    main()
