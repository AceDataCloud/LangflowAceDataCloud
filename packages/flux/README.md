# Flux Image by Ace Data Cloud for Langflow

<img src="https://cdn.acedata.cloud/ogm2oa.png" alt="Flux product artwork" width="64" height="64">

Install **Flux Image by Ace Data Cloud** for a text-to-image flow with **Flux Generate** and **Flux Retrieve Task**. The components use Flux's public image and task APIs.

## Install

```bash
python -m pip install "lfx-acedatacloud-flux==0.1.8"
lfx extension list
```

You can also install the independent wheel from the [GitHub release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.8). Install it in the same environment as Langflow 1.12.5 or later, then restart Langflow. The service and aggregate bundles use distinct component IDs and can coexist. Each wheel contains its own credential-free examples.

## Connect your application API key

1. Copy your application API key from the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen), or create one under **Manage Keys**. If the key uses **Allowed APIs**, allow `/flux/images` and `/flux/tasks`.
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY`. Save the raw key and bind **Ace Data Cloud API key** on both nodes to that Credential.

## Generate and retrieve

The example sends one text-to-image request to `POST /flux/images` using `flux-dev`, `action=generate`, a prompt, output size and image count. The example uses `async=true` and passes the resulting task ID to **Flux Retrieve Task**.

The reader calls `POST /flux/tasks` for the same task and exposes completed images in `media_urls`. If a response is still pending, use the retrieve-only example with the original task ID. If submission times out, check your [Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) for the original task or trace ID before submitting again. Generation may use Credits. [Flux API contract](https://docs.acedata.cloud/openapi/flux.json)

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/flux_zh_CN.md)
