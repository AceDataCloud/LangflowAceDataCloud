"""Seedream task reader."""

from lfx_acedatacloud.components.base import AceTaskComponent, task_inputs


class SeedreamRetrieveTaskComponent(AceTaskComponent):
    display_name = "Seedream Retrieve Task by Ace Data Cloud"
    description = "Retrieve the result of an existing Seedream task."
    icon = "Image"
    documentation = "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/seedream.md"
    service_name = "seedream"
    inputs = task_inputs("seedream")
