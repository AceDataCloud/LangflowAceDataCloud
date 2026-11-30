"""Wan generation component."""

from lfx_acedatacloud.components.base import AceGenerationComponent, generation_inputs


class WanGenerateComponent(AceGenerationComponent):
    display_name = "Wan Generate by Ace Data Cloud"
    description = "Generate a Wan video from text."
    icon = "Clapperboard"
    documentation = (
        "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/wan.md"
    )
    service_name = "wan"
    inputs = generation_inputs("wan")
