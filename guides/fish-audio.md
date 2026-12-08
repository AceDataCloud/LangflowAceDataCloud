# Fish Audio by Ace Data Cloud for Langflow

<img src="https://cdn.acedata.cloud/e40fccc727.png" alt="Fish Audio product artwork" width="64" height="64">

Synthesize speech from text. The example uses MP3 output and may take an existing authorized voice reference ID. The independent package provides **Fish Audio Generate** and **Fish Audio Retrieve Task**.

## Install

```bash
python -m pip install "lfx-acedatacloud-fish-audio==0.1.9"
lfx extension list
```

The [GitHub release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.9) also provides the standalone wheel. Install it in the same Python environment as Langflow 1.12.5 or later, then restart the host. The independent package can coexist with the aggregate. Use the credential-free example flows bundled in `lfx_acedatacloud_fish_audio/examples/`.

## Connect your application API key

1. Copy your application API key from the Applications console, or create one under **Manage Keys**. When using **Allowed APIs**, allow `/fish/tts` and `/fish/tasks`. [Applications console](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY`. Save the raw key and bind **Ace Data Cloud API key** on both nodes to the Credential.

## Submit and check a task

The component sets `s2-pro` in the `model` HTTP header. A synchronous result can pass through the reader. A pending result can be queried by the original task ID. The asynchronous example sends one request to `POST /fish/tts` and passes the original task ID to **Fish Audio Retrieve Task**.

The reader calls `POST /fish/tasks`. Use the retrieve-only example with the same ID while a task is pending. If submission times out, check your application history for the original task before submitting again. Generation may use Credits. [Application history](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) · [Fish Audio API contract](https://docs.acedata.cloud/openapi/fish.json)

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/fish-audio_zh_CN.md)
