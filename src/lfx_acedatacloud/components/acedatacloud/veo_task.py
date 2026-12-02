"""Veo task reader."""

from lfx_acedatacloud.components.base import AceTaskComponent, task_inputs


class VeoRetrieveTaskComponent(AceTaskComponent):
    display_name = "Veo Retrieve Task by Ace Data Cloud"
    description = "Retrieve the result of an existing Veo task."
    icon = "Clapperboard"
    documentation = (
        "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/veo.md"
    )
    service_name = "veo"
    inputs = task_inputs("veo")
