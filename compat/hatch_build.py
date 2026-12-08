"""Package the existing service implementation under its original import paths."""

from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class LegacyBuildHook(BuildHookInterface):
    def initialize(self, version, build_data):
        root = Path(self.root)
        source = root.parent / "src" / "lfx_acedatacloud"
        if not (source / "components" / "base.py").is_file():
            # The source archive already contains the complete runtime.
            return
        prefix = (
            "lfx_acedatacloud"
            if self.target_name == "wheel"
            else "src/lfx_acedatacloud"
        )
        for path in [
            source / "client.py",
            source / "specs.py",
            *(source / "components").rglob("*.py"),
        ]:
            relative = path.relative_to(source)
            build_data["force_include"][str(path)] = f"{prefix}/{relative.as_posix()}"
