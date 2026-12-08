# Midjourney by Ace Data Cloud for Langflow

Install in Langflow's Python environment:

```bash
python -m pip install lfx-acedatacloud-midjourney
```

![Midjourney](https://cdn.acedata.cloud/wto43b.png)

Install **Midjourney Generate** and **Midjourney Retrieve Task** for text-to-image workflows in Langflow 1.12.5 or later.

## Install

Install the public wheel in Langflow's Python environment. Running the nodes requires an Ace Data Cloud application API key with existing Midjourney API access.

```bash
python -m pip install "https://github.com/AceDataCloud/ModelProviderLangflow/releases/download/midjourney-v0.1.9/lfx_acedatacloud_midjourney-0.1.9-py3-none-any.whl"
lfx extension list
```

Restart Langflow. Find **Midjourney by Ace Data Cloud** under Components. The wheel ships two credential-free JSON files in `lfx_acedatacloud_midjourney/examples/`. Import `midjourney.json` to generate and query together, or `retrieve_only/midjourney.json` to look up an existing task.

## Connect your application API key

1. In the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen), use an application with existing Midjourney API access. Copy its API key or create an integration key under **Manage Keys**. If you restrict **Allowed APIs**, allow `/midjourney/imagine` and `/midjourney/tasks`.
2. In **Settings → Global Variables → Add New**, create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token. In both nodes, bind **Ace Data Cloud API key** to that Credential.

## Generate and retrieve

Enter a prompt and run the connected flow once. The example uses Version `8.2`, Mode `fast`, and a prompt ending with `--ar 1:1`. Generate sends `action=generate` and `async=true` to return a task ID for the connected reader.

The reader sends `POST /midjourney/tasks` with the original task ID. A successful response surfaces the image URLs in `media_urls`. If the task is still pending, use the retrieve-only flow with the original task ID. If the submit response times out, paste the **Trace ID** from request history into the reader.

Check [current model pricing](https://platform.acedata.cloud/models?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) before submission and match the original task or trace to a record in [Usage History](https://platform.acedata.cloud/console/usages?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen).

[API definitions](https://platform.acedata.cloud/api/v1/services/midjourney/?lang=en) · [简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/midjourney_zh_CN.md)
