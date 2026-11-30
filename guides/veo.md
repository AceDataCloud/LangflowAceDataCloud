# Veo by Ace Data Cloud for Langflow

The Veo bundle adds **Veo Generate** and **Veo Retrieve Task** for text-to-video workflows.

## Install

Build from the [complete source checkout](https://github.com/AceDataCloud/LangflowAceDataCloud/tree/main/packages/veo) using Langflow's Python environment, then restart Langflow.

```bash
python -m pip install ./packages/veo
lfx extension list
```

Find **Veo by Ace Data Cloud** in Components. Its wheel contains two credential-free JSON flows under `lfx_acedatacloud_veo/examples/`. Open the generation flow to submit and query together, or the `retrieve_only` flow to check an existing task. The same service is also available in the [aggregate bundle](https://github.com/AceDataCloud/LangflowAceDataCloud). The two bundles have distinct component IDs and can coexist.

## Connect your application API key

If your account has no General application yet, choose **Initialize General Application** in the Applications console first.

1. Copy your key from the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen), or create one under **Manage Keys**. If the key uses **Allowed APIs**, allow `/veo/videos` and `/veo/tasks`.
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token. In both nodes, bind **Ace Data Cloud API key** to that Credential.

## Generate and retrieve

Run **Veo Generate → Veo Retrieve Task** with a prompt and a text-to-video model. The default is `veo31-fast`. The model picker also includes `veo31`, `veo3-fast` and `veo3`. Generate sends `action=text2video` to `POST /veo/videos`. The example sets `async=true` to return a task ID for the connected reader.

The reader uses `POST /veo/tasks` with the original task ID. A successful response includes the video in `media_urls`. If it is pending after the configured wait, run the retrieve-only flow with the same task ID. If the submit response times out, use **Trace ID** from request history in the reader.

Check [current model pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) before submission and match the original task or trace to a record in [Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

[简体中文](https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/veo_zh_CN.md)
