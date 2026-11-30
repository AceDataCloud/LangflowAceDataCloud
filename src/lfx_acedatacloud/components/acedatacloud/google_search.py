"""Google Search component."""

from typing import ClassVar

from lfx.io import Output

from lfx_acedatacloud.components.base import (
    AceGenerationComponent,
    generation_inputs,
)


class GoogleSearchComponent(AceGenerationComponent):
    display_name = "Google Search by Ace Data Cloud"
    description = "Search Google for web, image, news, map, place or video results."
    icon = "Search"
    documentation = "https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/google-search.md"
    service_name = "google_search"
    inputs = generation_inputs("google_search")
    outputs: ClassVar[list[Output]] = [
        Output(display_name="Search results", name="result", method="run")
    ]
