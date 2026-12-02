from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from lfx.custom.utils import create_component_template
from lfx.extension.loader import load_extension
from lfx.extension.manifest import load_manifest
from lfx.schema.data import Data

from lfx_acedatacloud.client import AceAPIError, normalize, post_json, scrub
from lfx_acedatacloud.components.acedatacloud.fish_audio_task import (
    FishAudioRetrieveTaskComponent,
)
from lfx_acedatacloud.components.acedatacloud.google_search import GoogleSearchComponent
from lfx_acedatacloud.components.acedatacloud.gpt_image import GPTImageGenerateComponent
from lfx_acedatacloud.components.acedatacloud.gpt_image_task import (
    GPTImageRetrieveTaskComponent,
)
from lfx_acedatacloud.components.acedatacloud.midjourney_task import (
    MidjourneyRetrieveTaskComponent,
)
from lfx_acedatacloud.components.acedatacloud.suno_task import SunoRetrieveTaskComponent
from lfx_acedatacloud.components.acedatacloud.veo import VeoGenerateComponent
from lfx_acedatacloud.components.acedatacloud.veo_task import VeoRetrieveTaskComponent
from lfx_acedatacloud.components.base import _payload, generation_inputs
from lfx_acedatacloud.provider import (
    API_BASE,
    PUBLIC_CHAT_CATALOG,
    ChatAceDataCloud,
    _is_chat_model,
    fetch_live_models,
    load_catalog,
)
from lfx_acedatacloud.specs import SERVICES

ROOT = Path(__file__).resolve().parents[1] / "src" / "lfx_acedatacloud"


def test_manifest_loads_every_named_service_and_its_task_reader() -> None:
    result = load_extension(ROOT)
    assert not result.errors
    names = {component.class_name for component in result.components}
    assert len(names) == 35
    for slug, spec in SERVICES.items():
        related = [
            component
            for component in result.components
            if component.klass.service_name == slug
        ]
        assert len(related) == (
            1 + int(bool(spec.task_path)) + int(slug == "acemusic")
        ), slug
        assert all(component.bundle == "ace_data_cloud" for component in related)


def test_manifest_has_provider_and_bundle() -> None:
    manifest = load_manifest(ROOT).manifest
    assert manifest.providers[0].provider_id == "acedatacloud"
    assert manifest.bundles[0].name == "ace_data_cloud"
    # Langflow renders api_docs_url as the provider's credential-acquisition link.
    credential_url = urlsplit(manifest.providers[0].metadata["api_docs_url"])
    assert credential_url.scheme == "https"
    assert credential_url.netloc == "platform.acedata.cloud"
    assert credential_url.path == "/console/applications"
    assert parse_qs(credential_url.query) == {
        "utm_source": ["langflow"],
        "utm_medium": ["referral"],
        "utm_campaign": ["evergreen"],
    }


def test_ui_templates_keep_generation_and_retrieval_forms_separate() -> None:
    generated, _ = create_component_template(
        component_extractor=GPTImageGenerateComponent()
    )
    retrieved, _ = create_component_template(
        component_extractor=GPTImageRetrieveTaskComponent()
    )
    assert generated["display_name"] == "GPT Image Generate by Ace Data Cloud"
    assert retrieved["display_name"] == "GPT Image Retrieve Task by Ace Data Cloud"
    assert (
        "prompt" in generated["field_order"]
        and "task_id" not in generated["field_order"]
    )
    assert (
        "task_id" in retrieved["field_order"]
        and "prompt" not in retrieved["field_order"]
    )


def test_branded_chat_model_cannot_change_api_host() -> None:
    model = ChatAceDataCloud(
        model="gpt-4.1-mini", api_key="test-only", base_url="https://example.org/v1"
    )
    assert str(model.openai_api_base).rstrip("/") == API_BASE
    assert model.max_retries == 0
    assert any(item["name"] == "gpt-4.1-mini" for item in load_catalog())
    assert not any(item["tool_calling"] for item in load_catalog())
    assert _is_chat_model({"id": "gpt-4.1-mini", "type": "chat"})
    assert not _is_chat_model({"id": "gpt-image-2", "type": "image"})
    assert not _is_chat_model(
        {"id": "gpt-4o-image", "type": "chat", "capabilities": ["image_generation"]}
    )


def test_live_models_use_current_typed_catalog_and_account_visibility(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []

    def fake_get(url: str, **kwargs: object) -> httpx.Response:
        calls.append(url)
        if url == PUBLIC_CHAT_CATALOG:
            assert kwargs["params"] == {"type": "chat", "limit": 200}
            assert "headers" not in kwargs
            rows = [
                {"id": "gpt-4.1-mini", "type": "chat", "capabilities": []},
                {"id": "new-chat-model", "type": "chat", "capabilities": ["reasoning"]},
                {
                    "id": "gpt-4o-image",
                    "type": "chat",
                    "capabilities": ["image_generation"],
                },
                {"id": "image-only", "type": "image"},
            ]
        else:
            assert url == f"{API_BASE}/models"
            assert kwargs["headers"] == {"Authorization": "Bearer test-secret"}
            rows = [
                {"id": "gpt-4.1-mini"},
                {"id": "new-chat-model"},
                {"id": "gpt-4o-image"},
                {"id": "account-only-model"},
            ]
        return httpx.Response(
            200, json={"data": rows}, request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(
        "lfx_acedatacloud.provider.get_provider_variable_value",
        lambda *_: "test-secret",
    )
    monkeypatch.setattr("lfx_acedatacloud.provider.httpx.get", fake_get)
    models = fetch_live_models("user-1")
    assert [item["name"] for item in models] == ["gpt-4.1-mini", "new-chat-model"]
    assert models[1]["reasoning"] is True
    assert all(item["tool_calling"] is False for item in models)
    assert calls == [f"{API_BASE}/models", PUBLIC_CHAT_CATALOG]


def test_live_models_do_not_claim_availability_without_both_catalogs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "lfx_acedatacloud.provider.get_provider_variable_value", lambda *_: None
    )
    assert fetch_live_models("user-1") == []

    monkeypatch.setattr(
        "lfx_acedatacloud.provider.get_provider_variable_value",
        lambda *_: "test-secret",
    )

    def fake_get(url: str, **_kwargs: object) -> httpx.Response:
        status = 503 if url == PUBLIC_CHAT_CATALOG else 200
        return httpx.Response(
            status,
            json={"data": [{"id": "gpt-4.1-mini"}]},
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr("lfx_acedatacloud.provider.httpx.get", fake_get)
    assert fetch_live_models("user-1") == []


def test_protocol_special_cases() -> None:
    assert generation_inputs("gpt_image")[-1].value == {"async": True}
    assert generation_inputs("google_search")[-1].value == {}

    def sample(slug: str, **values: object) -> tuple[str, dict, dict]:
        return _payload(SERVICES[slug], SimpleNamespace(**values))

    path, body, headers = sample("fish_audio", text="Hello", model="s2-pro")
    assert path == "/fish/tts" and headers["model"] == "s2-pro" and "model" not in body
    path, body, _ = sample("seedance", prompt="a cube rotates")
    assert path == "/seedance/videos" and body["content"] == [
        {"type": "text", "text": "a cube rotates"}
    ]
    assert "prompt" not in body
    path, body, _ = sample("minimax_h3", prompt="a cube rotates")
    assert path == "/minimax/videos" and isinstance(body["content"], list)
    path, body, _ = sample("wan", prompt="a cube rotates")
    assert path == "/wan/videos" and body["model"] == "wan3.0-video"
    assert body["audio"] is False and body["ratio"] == "16:9"
    path, body, _ = sample(
        "face_transform",
        action="swap",
        source_image_url="https://example.org/a.png",
        target_image_url="https://example.org/b.png",
    )
    assert path == "/face/swap" and "action" not in body and "image_url" not in body
    with pytest.raises(ValueError, match="Image size applies only"):
        sample("google_search", query="test", extra_parameters={"image_size": "large"})
    with pytest.raises(ValueError, match="Unsupported additional parameter"):
        sample(
            "gpt_image",
            prompt="test",
            extra_parameters={"url": "https://elsewhere.example"},
        )


def test_veo_text_model_and_same_task_contract(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    async def fake_post(path: str, key: str, body: dict, **_: object) -> dict:
        assert key == "test-key"
        calls.append((path, body))
        if path == "/veo/videos":
            return {"task_id": "original-task"}
        return {
            "id": "original-task",
            "finished_at": "2026-11-30T00:00:00Z",
            "response": {
                "success": True,
                "data": [{"video_url": "https://example.org/result.mp4"}],
            },
        }

    monkeypatch.setattr("lfx_acedatacloud.components.base.post_json", fake_post)
    generator = VeoGenerateComponent()
    model_input = next(item for item in generator.inputs if item.name == "model")
    assert model_input.value == "veo31-fast"
    assert model_input.options == ["veo31-fast", "veo31", "veo3-fast", "veo3"]
    generator.api_key = "test-key"
    generator.prompt = "Snow falls on a cedar tree"
    generator.model = "veo31"
    generator.extra_parameters = {"async": True, "translation": True}
    submitted = asyncio.run(generator.run())
    assert submitted.data["status"] == "pending"

    reader = VeoRetrieveTaskComponent()
    reader.api_key = "test-key"
    reader.submitted_task = submitted
    result = asyncio.run(reader.run())
    assert result.data["status"] == "succeeded"
    assert result.data["media_urls"] == ["https://example.org/result.mp4"]
    assert calls == [
        (
            "/veo/videos",
            {
                "action": "text2video",
                "prompt": "Snow falls on a cedar tree",
                "model": "veo31",
                "aspect_ratio": "16:9",
                "async": True,
                "translation": True,
            },
        ),
        ("/veo/tasks", {"action": "retrieve", "id": "original-task"}),
    ]

    calls.clear()
    reader.submitted_task = None
    reader.trace_id = "original-trace"
    assert asyncio.run(reader.run()).data["task_id"] == "original-task"
    assert calls == [
        ("/veo/tasks", {"action": "retrieve", "trace_id": "original-trace"})
    ]


@pytest.mark.parametrize(
    ("search_type", "filters", "result_field"),
    [
        ("search", {"range": "qdr:w"}, "organic"),
        ("images", {"image_size": "4mp"}, "images"),
    ],
)
def test_google_search_preserves_synchronous_results(
    monkeypatch: pytest.MonkeyPatch,
    search_type: str,
    filters: dict,
    result_field: str,
) -> None:
    calls = []
    upstream = {
        result_field: [{"title": "Langflow", "link": "https://www.langflow.org/"}]
    }

    async def fake_post(path: str, key: str, body: dict, **_: object) -> dict:
        assert key == "test-key"
        calls.append((path, body))
        return upstream

    monkeypatch.setattr("lfx_acedatacloud.components.base.post_json", fake_post)
    search = GoogleSearchComponent()
    search.api_key = "test-key"
    search.query = " Langflow "
    search.type = search_type
    search.country = "us"
    search.language = "en"
    search.extra_parameters = filters
    result = asyncio.run(search.run())
    assert result.data["status"] == "succeeded"
    assert result.data["task_id"] == ""
    assert result.data["result"] == upstream
    assert calls == [
        (
            "/serp/google",
            {
                "query": "Langflow",
                "type": search_type,
                "country": "us",
                "language": "en",
                "number": 3,
                "page": 1,
                **filters,
            },
        )
    ]


def test_submit_once_and_retrieve_same_task_without_regeneration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, dict]] = []

    async def fake_post(
        path: str, key: str, body: dict, *, headers: dict | None = None
    ) -> dict:
        assert key == "test-secret"
        calls.append((path, body))
        if path == "/openai/images/generations":
            return {"task_id": "task-1", "status": "pending"}
        return {
            "id": "task-1",
            "finished_at": "2026-10-09T00:00:00Z",
            "response": {
                "status": "succeeded",
                "data": {"image_url": "https://example.org/result.png"},
            },
        }

    monkeypatch.setattr("lfx_acedatacloud.components.base.post_json", fake_post)
    generator = GPTImageGenerateComponent()
    generator.api_key = "test-secret"
    generator.prompt = "A blue paper sphere"
    submitted = asyncio.run(generator.run())
    assert submitted.data["task_id"] == "task-1"
    assert submitted.data["status"] == "pending"
    query = GPTImageRetrieveTaskComponent()
    query.api_key = "test-secret"
    query.submitted_task = submitted
    query.wait_seconds = 0
    completed = asyncio.run(query.run())
    assert completed.data["status"] == "succeeded"
    assert completed.data["media_urls"] == ["https://example.org/result.png"]
    assert [path for path, _ in calls] == [
        "/openai/images/generations",
        "/openai/tasks",
    ]
    assert calls[-1][1] == {"action": "retrieve", "id": "task-1"}


def test_task_reader_rejects_cross_service_task_before_http() -> None:
    query = GPTImageRetrieveTaskComponent()
    query.api_key = "test-secret"
    query.submitted_task = Data(data={"service": "suno", "task_id": "task-1"})
    with pytest.raises(ValueError, match="different"):
        asyncio.run(query.run())


def test_completed_synchronous_fish_result_passes_through_without_task_lookup() -> None:
    submitted = {
        "service": "fish_audio",
        "status": "succeeded",
        "success": True,
        "task_id": "",
        "media_urls": ["https://example.org/audio.mp3"],
    }
    query = FishAudioRetrieveTaskComponent()
    query.api_key = "test-secret"
    query.submitted_task = Data(data=submitted)
    result = asyncio.run(query.run()).data
    assert result == submitted


def test_trace_recovery_reads_existing_task_without_resubmitting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, dict]] = []

    async def fake_post(
        path: str, key: str, body: dict, *, headers: dict | None = None
    ) -> dict:
        calls.append((path, body))
        return {
            "id": "recovered-task",
            "finished_at": "2026-10-09T00:00:00Z",
            "response": {
                "status": "succeeded",
                "data": {"image_url": "https://example.org/result.png"},
            },
        }

    monkeypatch.setattr("lfx_acedatacloud.components.base.post_json", fake_post)
    query = MidjourneyRetrieveTaskComponent()
    query.api_key = "test-secret"
    query.trace_id = "known-trace"
    query.wait_seconds = 0
    result = asyncio.run(query.run()).data
    assert calls == [
        ("/midjourney/tasks", {"action": "retrieve", "trace_id": "known-trace"})
    ]
    assert result["task_id"] == "recovered-task" and result["status"] == "succeeded"
    assert result["trace_id"] == "known-trace"
    assert "trace_id" not in {field.name for field in SunoRetrieveTaskComponent.inputs}


def test_pending_trace_without_task_id_remains_queryable() -> None:
    result = normalize(
        {"finished_at": None, "response": None},
        service="midjourney",
        retrieved=True,
        requested_trace_id="known-trace",
    )
    assert result["status"] == "pending" and result["task_id"] == ""
    assert result["trace_id"] == "known-trace"


def test_midjourney_preview_requires_a_terminal_marker() -> None:
    preview = {
        "id": "task-1",
        "response": {"raw_image_url": "https://example.org/preview.png"},
    }
    pending = normalize(
        preview, service="midjourney", retrieved=True, requested_task_id="task-1"
    )
    assert pending["status"] == "pending" and pending["media_urls"] == []

    preview["finished_at"] = 1791504000
    completed = normalize(
        preview, service="midjourney", retrieved=True, requested_task_id="task-1"
    )
    assert completed["status"] == "succeeded"
    assert completed["media_urls"] == ["https://example.org/preview.png"]


def test_pending_preview_is_not_a_completed_result() -> None:
    result = normalize(
        {
            "finished_at": None,
            "response": {"image_url": "https://example.org/preview.png"},
        },
        service="gpt_image",
        retrieved=True,
        requested_task_id="task-1",
    )
    assert (
        result["status"] == "pending"
        and not result["success"]
        and result["media_urls"] == []
    )
    failed = normalize(
        {
            "finished_at": "2026-10-09T00:00:00Z",
            "response": {"status": "failed", "error": {"message": "private"}},
        },
        service="gpt_image",
        retrieved=True,
        requested_task_id="task-1",
    )
    assert failed["status"] == "failed"
    assert "private" not in str(failed)


def test_result_scrubbing_removes_credentials_and_internal_routes() -> None:
    data = scrub(
        {
            "api_key": "secret",
            "supplier": "hidden",
            "data": [
                {"image_url": "https://example.org/a.png", "request_body": "secret"}
            ],
        }
    )
    assert "secret" not in str(data) and "hidden" not in str(data)
    assert data["data"][0]["image_url"] == "https://example.org/a.png"


def test_http_errors_never_include_token_or_service_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            403, json={"message": "test-secret should stay private"}
        )
    )
    original_client = httpx.AsyncClient

    def make_client(**kwargs: object) -> httpx.AsyncClient:
        return original_client(transport=transport, **kwargs)

    monkeypatch.setattr("lfx_acedatacloud.client.httpx.AsyncClient", make_client)
    with pytest.raises(AceAPIError) as caught:
        asyncio.run(post_json("/serp/google", "test-secret", {"query": "test"}))
    assert "403" in str(caught.value)
    assert "test-secret" not in str(caught.value)


def test_importable_examples_have_no_keys_and_connect_existing_nodes() -> None:
    import json

    examples = sorted((ROOT.parents[1] / "examples").glob("*.json"))
    queries = sorted((ROOT.parents[1] / "examples" / "retrieve_only").glob("*.json"))
    assert len(examples) == 19 and len(queries) == 16
    for path in [*examples, *queries]:
        flow = json.loads(path.read_text())
        nodes = flow["data"]["nodes"]
        node_ids = {node["id"] for node in nodes}
        if (
            path.parent.name == "examples"
            and path.stem in SERVICES
            and SERVICES[path.stem].task_path
        ):
            generator = next(
                node for node in nodes if "GenerateComponent" in node["data"]["type"]
            )
            assert generator["data"]["node"]["template"]["extra_parameters"][
                "value"
            ] == {"async": True}
        for node in nodes:
            field = node["data"]["node"]["template"].get("api_key")
            if field:
                assert field["value"] in ("", None), path
        for edge in flow["data"]["edges"]:
            assert edge["source"] in node_ids and edge["target"] in node_ids, path
        if path.parent.name == "retrieve_only":
            assert len(nodes) == 2 and len(flow["data"]["edges"]) == 1
            assert not any(
                "GenerateComponent" in node["data"]["type"] for node in nodes
            )


def test_service_first_labels_keep_stable_saved_flow_ids() -> None:
    loaded = load_extension(ROOT)
    for component in loaded.components:
        if component.klass.service_name in {
            "suno",
            "seedance",
            "happy_horse",
            "gpt_image",
            "nano_banana",
        }:
            assert component.klass.display_name.endswith("by Ace Data Cloud")
            assert component.klass.icon in {"Music", "Clapperboard", "Image"}
            assert component.namespaced_id.startswith("ext:ace_data_cloud:")
            assert component.klass.documentation.startswith(
                "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/v0.1.3/guides/"
            )


def test_top_service_examples_show_candidate_service_labels() -> None:
    import json

    for slug in ("suno", "seedance", "happy_horse", "gpt_image", "nano_banana"):
        for folder in ("examples", "examples/retrieve_only"):
            flow = json.loads((ROOT.parents[1] / folder / f"{slug}.json").read_text())
            for node in flow["data"]["nodes"]:
                if node["data"]["type"].startswith("ext:ace_data_cloud:"):
                    form = node["data"]["node"]
                    assert form["display_name"].endswith("by Ace Data Cloud")
                    assert "by Ace Data Cloud" in form["template"]["code"]["value"]
                    assert form["extension_version"] == "0.1.3"


def test_acemusic_generation_and_partial_task_keep_public_contract(monkeypatch):
    from lfx_acedatacloud.components.acedatacloud.acemusic import (
        AceMusicGenerateComponent,
    )
    from lfx_acedatacloud.components.acedatacloud.acemusic_task import (
        AceMusicRetrieveTaskComponent,
    )

    calls = []

    async def post(path, key, body, **kwargs):
        calls.append((path, body))
        if path.endswith("/audios"):
            return {"task_id": "saved"}
        return {
            "id": "saved",
            "finished_at": 1,
            "response": {
                "status": "partial_failed",
                "success": False,
                "data": [
                    {"state": "succeeded", "audio_url": "https://example.com/song.mp3"},
                    {"state": "failed", "audio_url": "https://example.com/preview.mp3"},
                ],
            },
        }

    monkeypatch.setattr("lfx_acedatacloud.components.base.post_json", post)
    submit = SimpleNamespace(
        service_name="acemusic",
        api_key="fixture",
        prompt="Folk song",
        model="acemusic-v1.1",
        extra_parameters={"async": True},
    )
    created = asyncio.run(AceMusicGenerateComponent.run(submit))
    read = SimpleNamespace(
        service_name="acemusic",
        api_key="fixture",
        submitted_task=created,
        wait_seconds=0,
    )
    result = asyncio.run(AceMusicRetrieveTaskComponent.run(read)).data
    assert calls == [
        (
            "/acemusic/audios",
            {
                "action": "generate",
                "custom": False,
                "model": "acemusic-v1.1",
                "prompt": "Folk song",
                "async": True,
            },
        ),
        ("/acemusic/tasks", {"action": "retrieve", "id": "saved"}),
    ]
    assert result["status"] == "partial_failed" and result["success"] is False
    assert result["media_urls"] == ["https://example.com/song.mp3"]


def test_acemusic_assets_use_explicit_operations_and_never_resubmit_reads(monkeypatch):
    from lfx_acedatacloud.components.acedatacloud import acemusic_assets

    calls = []

    async def post(path, key, body):
        calls.append((path, body))
        return (
            {"items": [], "count": 0}
            if body["action"] == "retrieve"
            else {"task_id": "saved"}
        )

    monkeypatch.setattr(acemusic_assets, "post_json", post)
    component = SimpleNamespace(
        api_key="fixture",
        action="retrieve",
        asset_id="",
        url="",
        asset_type="image",
        page=2,
        page_size=20,
        asset_name="",
    )
    assert asyncio.run(acemusic_assets.AceMusicAssetsComponent.run(component)).data == {
        "items": [],
        "count": 0,
    }
    component.action = "upload"
    component.url = "https://example.org/ref.png"
    assert (
        asyncio.run(acemusic_assets.AceMusicAssetsComponent.run(component)).data[
            "task_id"
        ]
        == "saved"
    )
    assert calls == [
        (
            "/acemusic/assets",
            {"action": "retrieve", "page": 2, "page_size": 20, "type": "image"},
        ),
        (
            "/acemusic/assets",
            {
                "action": "upload",
                "url": "https://example.org/ref.png",
                "type": "image",
                "async": True,
            },
        ),
    ]
