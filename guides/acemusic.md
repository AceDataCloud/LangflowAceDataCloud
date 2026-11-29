# ACE Music for Langflow

Install the ACE Music wheel from the [v0.1.5 GitHub release](https://github.com/AceDataCloud/LangflowAceDataCloud/releases/tag/v0.1.5) in the Langflow environment, or run `python -m pip install ./packages/acemusic` from its source checkout. Restart Langflow and search Components for **ACE Music**. The standalone package and the aggregate both provide Generate, Retrieve Task, and Assets.

Create a private Langflow credential containing an [Ace Data Cloud application API key](https://platform.acedata.cloud/console/applications) with access to `/acemusic/audios` and `/acemusic/tasks`. Bind the credential to both nodes. Enter a musical idea and choose `acemusic-v1.1` or `acemusic-v1`. Generate submits one paid song request. Connect its result to Retrieve Task or paste the original task ID. You can run the retrieve-only example while the task is pending. A partial result keeps delivered media and reports `partial_failed`. [Public contract](https://github.com/AceDataCloud/ACEMusicAPI)

Use the Assets component to import a MIDI file or video, read an owned asset by ID, or list your assets. Image imports and generation from an image currently return HTTP 503. Existing image assets remain readable. Supply its asset ID and type together on a v1.1 Generate node. The assets API permission is required for imports and reads.
