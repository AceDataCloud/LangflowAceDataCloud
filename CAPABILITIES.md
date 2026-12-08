# Implemented API surface

These canvas operations are available through the individual service packages or the optional 1.x legacy extra. The default 1.x package registers the chat model provider.

This table describes the **first-run actions implemented by this extension**, not every action in the Ace Data Cloud APIs. The route and parameter contracts were checked against the public Ace API guides and the corresponding [Ace Data Cloud Dify submissions](https://github.com/orgs/AceDataCloud/repositories?q=Dify) on 9 October 2026. Each component fixes its public route; `extra_parameters` accepts only the allowlisted fields in [`specs.py`](src/lfx_acedatacloud/specs.py).

| Service | First-run operation | Submit route | Task route | Component evidence |
| --- | --- | --- | --- | --- |
| GPT Image | `gpt-image-2`, low quality, one 1024×1024 image | `/openai/images/generations` | `/openai/tasks` | New submit, completion, media, billing |
| Suno | `chirp-v6` short instrumental | `/suno/audios` | `/suno/tasks` | New component call, completion, media 200, one bill |
| Seedance | Text content to `doubao-seedance-2-0-mini-260615` video, 480p, no audio | `/seedance/videos` | `/seedance/tasks` | New component call, completion, media 200, one bill |
| Fish Audio | `s2-pro` MP3 speech; model is a request header | `/fish/tts` | `/fish/tasks` when async | New component call, completion, media 200, one bill |
| Seedream | `doubao-seedream-5-0-lite-260128` image, 2K | `/seedream/images` | `/seedream/tasks` | New component call, completion, media 200, one bill |
| Happy Horse | `happyhorse-1.1-t2v` video, 3 seconds | `/happyhorse/videos` | `/happyhorse/tasks` | New component call, completion, media 200, one bill |
| Qwen Image | `qwen-image-3.0` image | `/qwen-image/images` | `/qwen-image/tasks` | New component call, completion, media 200, one bill |
| Veo | `veo31-fast` text-to-video | `/veo/videos` | `/veo/tasks` | New component call, completion, media 200, one bill |
| Google Search | Three web search results | `/serp/google` | Synchronous | New call and billing |
| Grok Video | `grok-imagine-video-1.5-fast:reverse` video, 480p | `/grok/videos` | `/grok/tasks` | New component call, completion, media 200, one bill |
| Face Transform | Analyze image keypoints; action selector also maps six other published face routes | `/face/analyze` for first run | Synchronous | New keypoints call and billing |
| Midjourney | Version 8.2 image, fast mode | `/midjourney/imagine` | `/midjourney/tasks` | New component call, completion, media 200, one bill |
| Flux | `flux-dev` image, 1024×1024 | `/flux/images` | `/flux/tasks` | New component call, completion, media 200, one bill |
| MiniMax H3 | `MiniMax-H3` video; text is a content array | `/minimax/videos` | `/minimax/tasks` | New component call, completion, media 200, one bill |
| Wan | `wan3.0-video` text-to-video, 720P, audio off | `/wan/videos` | `/wan/tasks` | New component call, completion, media 200, one bill |
| Kling | `kling-v3-turbo` text-to-video, standard mode | `/kling/videos` | `/kling/tasks` | New component call, completion, media 200, one bill |
| Hailuo | `generate` with text or a first image | `/hailuo/videos` | `/hailuo/tasks` | Installed LFX graph and isolated fixture; no new production call or bill |
| Nano Banana | `nano-banana-2-lite` image, 1K | `/nano-banana/images` | `/nano-banana/tasks` | New component call, completion, media 200, one bill |

The model Provider uses the fixed Ace Data Cloud OpenAI-compatible `/v1` endpoint. It registers `ChatAceDataCloud`, includes five known starter rows, and intersects the current public `type=chat` catalog with the authenticated `/v1/models` list when a key is connected. A key is required to invoke models. New text chat IDs can appear without updating this package; image-generation variants and embedding IDs are excluded. The catalog does not declare per-model tool-calling support, so the Provider does not advertise it to Langflow's Agent picker. Chat Completions does not automatically retry. The `gpt-4.1-mini` model completed a real Langflow flow with 16 tokens and a matching Credits usage record.

For the 15 asynchronous families in the published aggregate 0.1.10, Generate and Retrieve Task are separate. The source adds a sixteenth, Hailuo; a terminal Hailuo response without a video URL is `incomplete`. First-run flows request `{"async": true}` to return a task ID early. Generate sends one HTTP request and never retries automatically. Retrieve Task uses only the relevant `/tasks` route and accepts a connected result or an existing literal task ID. GPT Image, Midjourney, and Veo also support read-only lookup by trace ID. A synchronously completed Fish Audio result passes through its reader without a second API call. Media URLs are shown only when status is `succeeded`; a pending result is never treated as completion. Retrieve-only examples have no generation node.

Advanced actions such as edit, extend, batch retrieval, voice management, video lip sync, or face transformations beyond keypoints are **not all represented by first-run flows**. They require their own UI fields and tests before being claimed as Langflow-supported. Hailuo is a newer standalone package; the published aggregate 0.1.10 predates it. Luma and Producer remain outside this bundle.

The standalone Veo 0.1.13 supports frame and reference-image modes and correctly handles synchronous terminal responses in fixtures; the historical live result above covers text-to-video only. Veo upsample, extend, objects, reshoot and batch retrieval are not exposed by this package.

Validation evidence: `lfx extension validate --execute-imports` passed, the public 0.1.1 wheel loaded 32 named service components and the model Provider in a fresh Langflow 1.12.5 environment, and the 18 first-run plus 15 retrieve-only JSON files were imported. New component calls were made for all 14 other media services after the GPT Image UI run; each reached a terminal result, returned accessible media, and matched exactly one billed usage record. Midjourney and Grok needed read-only recovery after their original synchronous submits timed out; no generation was retried. [Sanitized live readbacks](tests/evidence/) separate new paid calls, previous-task queries, and bills.
