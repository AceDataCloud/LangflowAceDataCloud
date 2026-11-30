"""Wan task reader."""

from lfx_acedatacloud.components.base import AceTaskComponent, task_inputs


class WanRetrieveTaskComponent(AceTaskComponent):
    display_name = "Wan Retrieve Task by Ace Data Cloud"
    description = "Retrieve the result of an existing Wan task."
    icon = "Clapperboard"
    documentation = (
        "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/wan.md"
    )
    service_name = "wan"
    inputs = task_inputs("wan")
