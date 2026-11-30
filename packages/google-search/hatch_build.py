# Generated from scripts/service_build_hook.py; do not edit.
"""Canonical build hook; generate package-local copies with service_packages.py.

Service wheels contain a namespaced subset of the existing implementation.
There is no aggregate extension dependency, provider registration, or shared
installed file. A service sdist contains the same subset and rebuilds offline.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


def service_flow(value, *, module: str, bundle: str, extension: str, version: str):
    """Rewrite saved component coordinates and embedded imports consistently."""
    if isinstance(value, dict):
        converted = {
            key: service_flow(
                item, module=module, bundle=bundle, extension=extension, version=version
            )
            for key, item in value.items()
        }
        if value.get("extension") == "lfx-acedatacloud" and "template" in converted:
            converted["extension_version"] = version
            code = converted["template"]["code"]["value"]
            converted["metadata"]["code_hash"] = hashlib.sha256(
                code.encode()
            ).hexdigest()[:12]
        return converted
    if isinstance(value, list):
        return [
            service_flow(
                item, module=module, bundle=bundle, extension=extension, version=version
            )
            for item in value
        ]
    if isinstance(value, str):
        if value == "ace_data_cloud":
            return bundle
        if value == "lfx-acedatacloud":
            return extension
        return (
            value.replace("ext:ace_data_cloud:", f"ext:{bundle}:")
            .replace(
                "_lfx_ext.official.ace_data_cloud.", f"_lfx_ext.official.{bundle}."
            )
            .replace("lfx_acedatacloud", module)
        )
    return value


class ServiceBuildHook(BuildHookInterface):
    """Stage one service from canonical source, or use its self-contained sdist."""

    def initialize(self, version: str, build_data: dict) -> None:
        """Include runtime helpers and only this service's component files."""
        config = self.metadata.hatch.config["service"]
        module = config["module"]
        service = config["key"]
        has_task = config.get("has-task", True)
        root = Path(self.root)
        canonical = root.parent.parent / "src" / "lfx_acedatacloud"
        if canonical.is_dir():
            self._stage = tempfile.TemporaryDirectory(prefix=f"{module}-")
            source = Path(self._stage.name) / module
            files = [
                "__init__.py",
                "client.py",
                "specs.py",
                "components/__init__.py",
                "components/base.py",
                "components/acedatacloud/__init__.py",
                f"components/acedatacloud/{service}.py",
            ]
            if has_task:
                files.append(f"components/acedatacloud/{service}_task.py")
            if service == "acemusic":
                files.append("components/acedatacloud/acemusic_assets.py")
            for relative in files:
                target = source / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                original = canonical / relative
                if not original.is_file() and original.name != "__init__.py":
                    raise FileNotFoundError(original)
                text = (
                    original.read_text(encoding="utf-8") if original.is_file() else ""
                )
                target.write_text(
                    text.replace("lfx_acedatacloud", module), encoding="utf-8"
                )
            manifest = {
                "$schema": "https://schemas.langflow.org/extension/v1.json",
                "id": self.metadata.core.name,
                "version": self.metadata.version,
                "name": config["display"],
                "description": self.metadata.core.description,
                "lfx": {"compat": ["1"]},
                "bundles": [
                    {
                        "name": config["bundle"],
                        "path": "components/acedatacloud",
                        "display_name": config["display"],
                        "icon": config["icon"],
                    }
                ],
                "capabilities": {"requiresCredentials": True},
            }
            (source / "extension.json").write_text(
                json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
            )
            # Preserve component IDs in legacy examples; service-specific imports
            # get new bundle coordinates and embedded imports at build time.
            examples = [f"{service}.json"]
            if has_task:
                examples.append(f"retrieve_only/{service}.json")
            for relative in examples:
                example = root.parent.parent / "examples" / relative
                target = source / "examples" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                payload = json.loads(example.read_text(encoding="utf-8"))
                # Import the standalone example as a new flow alongside the aggregate.
                payload.pop("id", None)
                target.write_text(
                    json.dumps(
                        service_flow(
                            payload,
                            module=module,
                            bundle=config["bundle"],
                            extension=self.metadata.core.name,
                            version=self.metadata.version,
                        ),
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
        else:
            source = root / "src" / module
            if not (source / "extension.json").is_file():
                raise RuntimeError("Build from a complete repository or service sdist")
        destination = f"src/{module}" if self.target_name == "sdist" else module
        build_data["force_include"][str(source)] = destination

    def finalize(self, version: str, build_data: dict, artifact_path: str) -> None:
        """Release temporary staging after Hatch has written the artifact."""
        if hasattr(self, "_stage"):
            self._stage.cleanup()
