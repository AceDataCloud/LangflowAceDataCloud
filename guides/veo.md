# Veo by Ace Data Cloud for Langflow

The standalone Veo bundle adds **Veo Generate** and **Veo Retrieve Task** for text, frame and reference-image video workflows. Ace Data Cloud provides this integration; endorsement by the service owner is not implied. The node uses Langflow's standard video icon.

## Install

Install version 0.1.13 in Langflow's Python environment, then restart Langflow.

```bash
python -m pip install "lfx-acedatacloud-veo==0.1.13"
lfx extension list
```

Find **Veo by Ace Data Cloud** in Components. Its wheel contains two credential-free JSON flows under `lfx_acedatacloud_veo/examples/`. Open the generation flow to submit and query together, or the `retrieve_only` flow to check an existing task. The [aggregate bundle](https://github.com/AceDataCloud/ModelProviderLangflow) can coexist with the standalone package and has distinct saved-flow IDs. The published aggregate 0.1.10 predates the new image modes; use the standalone 0.1.13 package for them.

## Connect your application API key

1. Copy your key from the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen), or create one under **Manage Keys**. If the key uses **Allowed APIs**, allow `/veo/videos` and `/veo/tasks`.
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token. In both nodes, bind **Ace Data Cloud API key** to that Credential.

## Generate and retrieve

Run **Veo Generate → Veo Retrieve Task**. The default remains `text2video` with `veo31-fast` and a required prompt. Select `image2video` and add one first-frame URL or two first/last-frame URLs, or select `ingredients2video` and add 1–3 reference-image URLs. Image URLs must be accessible HTTP(S) addresses without embedded credentials. Image modes accept an optional prompt. Ingredients mode uses `veo31-fast-ingredients` regardless of the model picker.

Generate submits one request to `POST /veo/videos`; the example sets `async=true` to return a task ID. Optional `resolution` values are `1080p`, `gif` and `4k`; 4K requires `text2video` with `veo31`. Set `resolution`, `translation`, `async`, or `callback_url` in **Additional route parameters**. The component does not expose `/veo/upsample`, `/veo/extend`, `/veo/objects`, or `/veo/reshoot`.

The reader uses `POST /veo/tasks` with the original task ID. A successful response includes the video in `media_urls`; a terminal result without a video is `incomplete`. If it is pending after the configured wait, run the retrieve-only flow with the same task ID. If the submit response times out, use **Trace ID** from request history in the reader. Do not rerun Generate just to check the task; each submission may be billed.

Check [current model pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) before submission and match the original task or trace to a record in [Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/veo_zh_CN.md)
