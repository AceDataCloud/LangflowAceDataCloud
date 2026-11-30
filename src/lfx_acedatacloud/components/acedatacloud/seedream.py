"""Seedream generation component."""

from lfx_acedatacloud.components.base import AceGenerationComponent, generation_inputs


class SeedreamGenerateComponent(AceGenerationComponent):
    display_name = "Seedream Generate by Ace Data Cloud"
    description = "Generate a Seedream image from text."
    icon = "Image"
    documentation = "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/seedream.md"
    service_name = "seedream"
    inputs = generation_inputs("seedream")
