# Midjourney by Ace Data Cloud for Langflow

Install **Midjourney Generate** and **Midjourney Retrieve Task** for text-to-image workflows in Langflow 1.12.5 or later.

## Install

In Langflow's Python environment, install `lfx-acedatacloud-midjourney` from [PyPI](https://pypi.org/project/lfx-acedatacloud-midjourney/) when the distribution is listed. To build from the [complete source checkout](https://github.com/AceDataCloud/LangflowAceDataCloud), use the following command.

```bash
python -m pip install ./packages/midjourney
lfx extension list
```

Restart Langflow. Find **Midjourney by Ace Data Cloud** under Components. The wheel ships two credential-free JSON files in `lfx_acedatacloud_midjourney/examples/`. Import `midjourney.json` to generate and query together, or `retrieve_only/midjourney.json` to look up an existing task.

## Connect your application API key

1. Copy your application API key from the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) or create one under **Manage Keys**. If you restrict **Allowed APIs**, allow `/midjourney/imagine` and `/midjourney/tasks`.
2. In **Settings → Global Variables → Add New**, create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token. In both nodes, bind **Ace Data Cloud API key** to that Credential.

## Generate and retrieve

Enter a prompt and run the connected flow once. The example uses Version `8.2`, Mode `fast`, and a prompt ending with `--ar 1:1`. Generate sends `action=generate` and `async=true` to return a task ID for the connected reader.

The reader sends `POST /midjourney/tasks` with the original task ID. A successful response surfaces the image URLs in `media_urls`. If the task is still pending, use the retrieve-only flow with the original task ID. If the submit response times out, paste the **Trace ID** from request history into the reader.

Check [current model pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) before submission and match the original task or trace to a record in [Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

[API reference](https://platform.acedata.cloud/documents/midjourney-imagine) · [简体中文](https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/midjourney_zh_CN.md)
