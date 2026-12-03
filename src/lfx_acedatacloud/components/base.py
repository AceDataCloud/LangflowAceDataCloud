"""Shared component implementation; each user-facing service has a named class."""

from __future__ import annotations

import asyncio
from typing import Any, ClassVar
from urllib.parse import urlsplit

from lfx.custom.custom_component.component import Component
from lfx.io import (
    BoolInput,
    DictInput,
    DropdownInput,
    HandleInput,
    IntInput,
    MessageTextInput,
    MultilineInput,
    Output,
    SecretStrInput,
)
from lfx.schema.data import Data

from lfx_acedatacloud.client import normalize, post_json
from lfx_acedatacloud.specs import FACE_PARAMETERS, FACE_PATHS, SERVICES, Field, Service

TRACE_QUERY_SERVICES = frozenset({"gpt_image", "midjourney", "veo"})
MAX_WAIT_SECONDS = 240


def _key(value: Any) -> str:
    if hasattr(value, "get_secret_value"):
        value = value.get_secret_value()
    return str(value or "").strip()


def _field_input(field: Field) -> Any:
    kwargs = {
        "name": field.name,
        "display_name": field.label,
        "required": field.required,
        "value": field.default,
    }
    if field.info:
        kwargs["info"] = field.info
    if field.options:
        return DropdownInput(
            **kwargs, options=list(field.options), combobox=field.name == "model"
        )
    if field.kind == "multiline":
        return MultilineInput(**kwargs, tool_mode=True)
    if field.kind == "int":
        return IntInput(**kwargs)
    if field.kind == "bool":
        return BoolInput(**kwargs)
    if field.kind == "list":
        kwargs["value"] = list(field.default)
        return MessageTextInput(**kwargs, is_list=True, tool_mode=True)
    return MessageTextInput(**kwargs, tool_mode=True)


def generation_inputs(service_name: str) -> list[Any]:
    service = SERVICES[service_name]
    return [
        SecretStrInput(
            name="api_key", display_name="Ace Data Cloud API key", required=True
        ),
        *(_field_input(field) for field in service.fields),
        DictInput(
            name="extra_parameters",
            display_name="Additional route parameters",
            value={"async": True} if service.task_path else {},
            advanced=True,
            info=(
                "Age needs age_infos, and gender needs gender_infos. Use the fields for the selected Face Transform action."
                if service_name == "face_transform"
                else "Only published fields for this action are accepted. Leave empty for the first run."
            ),
        ),
    ]


def task_inputs(service_name: str) -> list[Any]:
    service = SERVICES[service_name]
    inputs = [
        SecretStrInput(
            name="api_key", display_name="Ace Data Cloud API key", required=True
        ),
        HandleInput(
            name="submitted_task",
            display_name="Submitted task",
            input_types=["Data", "JSON"],
            required=False,
            info=f"Connect the {service.display} generation result to query the same task.",
        ),
        MessageTextInput(
            name="task_id",
            display_name="Task ID",
            required=False,
            info="Or paste an existing task ID. No generation is performed by this component.",
        ),
    ]
    if service_name in TRACE_QUERY_SERVICES:
        inputs.append(
            MessageTextInput(
                name="trace_id",
                display_name="Trace ID",
                required=False,
                advanced=True,
                info="Use a trace ID from request history if the paid submission timed out before returning a task ID.",
            )
        )
    inputs.append(
        IntInput(
            name="wait_seconds",
            display_name="Wait up to seconds",
            value=0,
            advanced=True,
            info="0 makes one read-only query; at most 240 seconds queries only this task.",
        )
    )
    return inputs


def _face_payload(
    body: dict[str, Any], extra: dict[str, Any]
) -> tuple[str, dict[str, Any], dict[str, str]]:
    action = body.pop("action", "keypoints")
    if action not in FACE_PATHS:
        raise ValueError("Unsupported face action.")

    parameters = {key: value for key, value in extra.items() if value is not None}
    if action in {"age", "gender"}:
        info_key = f"{action}_infos"
        if action in parameters:
            if info_key in parameters:
                raise ValueError(f"Use either {info_key} or the legacy {action} field.")
            parameters[info_key] = [{action: parameters.pop(action)}]
        items = parameters.get(info_key)
        if not isinstance(items, list) or not items:
            raise ValueError(f"{info_key} must be a non-empty list of objects.")
        for item in items:
            value = item.get(action) if isinstance(item, dict) else None
            if action == "age":
                if type(value) not in (int, float) or not 10 <= value <= 80:
                    raise ValueError(
                        "Each age_infos item needs a numeric age from 10 to 80."
                    )
            else:
                if type(value) not in (int, float) or value not in (0, 1):
                    raise ValueError("Each gender_infos item needs gender 0 or 1.")
                rect = item.get("face_rect")
                if rect is not None and (
                    not isinstance(rect, dict)
                    or set(rect) - {"x", "y", "width", "height"}
                    or any(
                        type(coordinate) not in (int, float)
                        for coordinate in rect.values()
                    )
                ):
                    raise ValueError(
                        "face_rect must be an object with numeric x, y, width, or height values."
                    )

    unsupported = set(parameters) - set(FACE_PARAMETERS[action])
    if unsupported:
        raise ValueError(
            f"Unsupported additional parameter for {action}: {min(unsupported)}."
        )
    if action == "swap":
        if not body.get("source_image_url") or not body.get("target_image_url"):
            raise ValueError("Face swap requires both source and target image URLs.")
        body.pop("image_url", None)
    else:
        if not body.get("image_url"):
            raise ValueError("Image URL is required for this face action.")
        body.pop("source_image_url", None)
        body.pop("target_image_url", None)
    body.update(parameters)
    return FACE_PATHS[action], body, {}


def _validate_veo_payload(body: dict[str, Any]) -> None:
    action = body.get("action", "text2video")
    if action not in {"text2video", "image2video", "ingredients2video"}:
        raise ValueError("Choose a supported Veo action.")
    if action == "text2video" and not body.get("prompt"):
        raise ValueError("Prompt is required for text-to-video.")

    model = body.get("model")
    if action == "ingredients2video":
        # The public endpoint forces this model for reference-image mode.
        body["model"] = "veo31-fast-ingredients"
    elif model not in {"veo31-fast", "veo31", "veo3-fast", "veo3"}:
        raise ValueError("Choose a supported Veo model for text or frame generation.")

    images = body.pop("image_urls", [])
    if not isinstance(images, (list, tuple)):
        raise TypeError("Reference image URLs must be a list.")
    if any(not isinstance(image, str) for image in images):
        raise ValueError("Each reference image must be an HTTP(S) URL.")
    images = [image.strip() for image in images if image.strip()]
    maximum = {"text2video": 0, "image2video": 2, "ingredients2video": 3}[action]
    if action == "text2video" and images:
        raise ValueError("Reference images are only accepted for image modes.")
    if action != "text2video" and not 1 <= len(images) <= maximum:
        raise ValueError(f"Provide 1 to {maximum} reference image URLs.")
    for image in images:
        try:
            parsed = urlsplit(image)
            valid = (
                parsed.scheme in {"http", "https"}
                and bool(parsed.hostname)
                and parsed.username is None
                and parsed.password is None
                and not any(char.isspace() for char in image)
            )
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(
                "Each reference image must be an HTTP(S) URL without credentials."
            )
    if images:
        body["image_urls"] = images

    aspect_ratio = body.get("aspect_ratio")
    if aspect_ratio is not None and aspect_ratio not in ("16:9", "9:16"):
        raise ValueError("Choose a supported Veo aspect ratio.")
    resolution = body.get("resolution")
    if resolution is not None and resolution not in ("1080p", "gif", "4k"):
        raise ValueError("Choose a supported Veo resolution.")
    if resolution == "4k" and (action != "text2video" or model != "veo31"):
        raise ValueError("4K is only supported for text-to-video with veo31.")


def _validate_google_search_payload(body: dict[str, Any]) -> None:
    query = body.get("query")
    if not isinstance(query, str) or not query.strip() or len(query) > 2048:
        raise ValueError("Search query must contain 1 to 2048 characters.")
    search_type = body.get("type", "search")
    if search_type not in ("search", "images", "news", "maps", "places", "videos"):
        raise ValueError("Choose a supported Google Search type.")
    for field in ("number", "page"):
        value = body.get(field)
        if value is not None and (type(value) is not int or not 1 <= value <= 100):
            raise ValueError(f"{field.capitalize()} must be an integer from 1 to 100.")
    for field in ("country", "language"):
        value = body.get(field)
        if value is not None and (not isinstance(value, str) or len(value) > 32):
            raise ValueError(f"{field.capitalize()} must be at most 32 characters.")
    search_range = body.get("range")
    if search_range is not None and search_range not in (
        "h",
        "d",
        "w",
        "m",
        "y",
        "qdr:h",
        "qdr:d",
        "qdr:w",
        "qdr:m",
        "qdr:y",
    ):
        raise ValueError("Choose a supported search time range.")
    image_size = body.get("image_size")
    if image_size is not None:
        if search_type != "images":
            raise ValueError("Image size applies only to image search.")
        if image_size not in (
            "large",
            "medium",
            "icon",
            "2mp",
            "4mp",
            "6mp",
            "8mp",
            "10mp",
            "12mp",
            "15mp",
            "20mp",
            "40mp",
            "70mp",
        ):
            raise ValueError("Choose a supported image size.")


def _payload(
    service: Service, component: Component
) -> tuple[str, dict[str, Any], dict[str, str]]:
    body = dict(service.fixed)
    for field in service.fields:
        value = getattr(component, field.name, field.default)
        if isinstance(value, str):
            value = value.strip()
        if field.required and (value is None or value == ""):
            raise ValueError(f"{field.label} is required.")
        if value is not None and value != "" and value != [] and value != ():
            body[field.name] = value
    extra = getattr(component, "extra_parameters", None) or {}
    if not isinstance(extra, dict):
        raise TypeError("Additional route parameters must be an object.")
    if service.name == "face_transform":
        return _face_payload(body, extra)
    unknown = set(extra) - set(service.advanced)
    if unknown:
        raise ValueError(f"Unsupported additional parameter: {min(unknown)}.")
    if set(extra) & set(body):
        raise ValueError(
            "Additional parameters may not override a visible or fixed field."
        )
    if service.name in {"hailuo", "veo"}:
        extra = dict(extra)
        boolean_fields = (
            ("async", "translation") if service.name == "veo" else ("async",)
        )
        for field in boolean_fields:
            if extra.get(field) is None:
                continue
            value = extra[field]
            if isinstance(value, bool):
                pass
            elif type(value) is int and value in (0, 1):
                extra[field] = bool(value)
            elif isinstance(value, str) and value.strip().lower() in (
                "true",
                "false",
                "1",
                "0",
            ):
                extra[field] = value.strip().lower() in ("true", "1")
            else:
                raise ValueError(f"{field.capitalize()} must be true or false.")
        if extra.get("callback_url") is not None and not isinstance(
            extra["callback_url"], str
        ):
            raise ValueError("Callback URL must be a string.")
    body.update({k: v for k, v in extra.items() if v is not None})
    path = service.path
    if service.name == "acemusic":
        if ("asset_id" in body or "asset_type" in body) and not (
            body.get("asset_id")
            and body.get("asset_type") in {"midi", "image", "video"}
            and body.get("model") == "acemusic-v1.1"
        ):
            raise ValueError(
                "Reference generation requires both an asset ID and type with acemusic-v1.1."
            )
        if len(body["prompt"]) > 20000:
            raise ValueError(
                "ACE Music accepts up to 20000 characters in a music idea."
            )
        if body.get("model") not in {"acemusic-v1.1", "acemusic-v1"}:
            raise ValueError("Choose a supported ACE Music model.")
    if service.name == "hailuo":
        if body.get("model") not in {
            "minimax-t2v",
            "minimax-i2v",
            "minimax-i2v-director",
        }:
            raise ValueError("Choose a supported Hailuo model.")
        if body["model"] in {"minimax-i2v", "minimax-i2v-director"} and not body.get(
            "first_image_url"
        ):
            raise ValueError("First image URL is required for image-to-video.")
    if service.name == "veo":
        _validate_veo_payload(body)
    if service.prompt_as_content:
        body["content"] = [{"type": "text", "text": body.pop("prompt")}]
    if service.name == "google_search":
        _validate_google_search_payload(body)
    headers = {}
    if service.fish_model_header:
        headers["model"] = str(body.pop("model"))
    for count_name in ("n", "count", "duration", "number", "page"):
        if (
            count_name in body
            and isinstance(body[count_name], int)
            and body[count_name] <= 0
        ):
            raise ValueError(f"{count_name} must be positive.")
    return path, body, headers


class AceGenerationComponent(Component):
    """Base for one explicit service action. Subclasses set service_name."""

    service_name: str = ""
    outputs: ClassVar[list[Output]] = [
        Output(display_name="Result and task ID", name="result", method="run")
    ]

    async def run(self) -> Data:
        service = SERVICES[self.service_name]
        path, body, headers = _payload(service, self)
        payload = await post_json(path, _key(self.api_key), body, headers=headers)
        return Data(data=normalize(payload, service=self.service_name))


class AceTaskComponent(Component):
    """Read only the submitted task ID; a workflow retry never generates media."""

    service_name: str = ""
    outputs: ClassVar[list[Output]] = [
        Output(display_name="Task result", name="result", method="run")
    ]

    async def run(self) -> Data:
        service = SERVICES[self.service_name]
        if not service.task_path:
            raise ValueError(f"{service.display} has no async task endpoint.")
        submitted = getattr(self, "submitted_task", None)
        linked = (
            submitted.data
            if isinstance(submitted, Data)
            else submitted
            if isinstance(submitted, dict)
            else None
        )
        if linked is not None and linked.get("service") != self.service_name:
            raise ValueError(
                "The connected task belongs to a different Ace Data Cloud service."
            )
        task_id = str(
            (linked or {}).get("task_id") or getattr(self, "task_id", "") or ""
        ).strip()
        if (
            linked is not None
            and not task_id
            and linked.get("status") in {"succeeded", "failed"}
        ):
            return Data(data=linked)
        trace_id = (
            str(getattr(self, "trace_id", "") or "").strip()
            if self.service_name in TRACE_QUERY_SERVICES
            else ""
        )
        if not task_id and not trace_id:
            raise ValueError("Connect a submitted task or enter its task or trace ID.")
        wait_seconds = int(getattr(self, "wait_seconds", 0) or 0)
        if not 0 <= wait_seconds <= MAX_WAIT_SECONDS:
            raise ValueError("Wait seconds must be from 0 to 240.")
        deadline = asyncio.get_running_loop().time() + wait_seconds
        lookup = (
            {"action": "retrieve", "id": task_id}
            if task_id
            else {"action": "retrieve", "trace_id": trace_id}
        )
        last_result = {
            "service": self.service_name,
            "status": "pending",
            "success": False,
            "task_id": task_id,
            "trace_id": trace_id,
            "media_urls": [],
            "result": {},
        }
        while True:
            if self.service_name in {"hailuo", "veo"} and wait_seconds:
                remaining = deadline - asyncio.get_running_loop().time()
                if remaining <= 0:
                    return Data(data=last_result)
                try:
                    payload = await asyncio.wait_for(
                        post_json(service.task_path, _key(self.api_key), lookup),
                        timeout=remaining,
                    )
                except TimeoutError:
                    return Data(data=last_result)
            else:
                payload = await post_json(service.task_path, _key(self.api_key), lookup)
            resolved_id = task_id or (
                str(payload.get("id") or payload.get("task_id") or "")
                if isinstance(payload, dict)
                else ""
            )
            result = normalize(
                payload,
                service=self.service_name,
                retrieved=True,
                requested_task_id=resolved_id,
                requested_trace_id=trace_id,
            )
            last_result = result
            if (
                result["status"] != "pending"
                or asyncio.get_running_loop().time() >= deadline
            ):
                return Data(data=result)
            await asyncio.sleep(
                min(5, max(0, deadline - asyncio.get_running_loop().time()))
            )
