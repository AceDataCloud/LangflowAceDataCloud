# MiniMax H3 by Ace Data Cloud for Langflow

Install in Langflow's Python environment:

```bash
python -m pip install lfx-acedatacloud-minimax-h3
```

<img src="https://cdn.acedata.cloud/2440b75bb8.png" alt="MiniMax H3 product artwork" width="64" height="64">

Generate video from text with MiniMax H3. The independent package provides **MiniMax H3 Generate** and **MiniMax H3 Retrieve Task**.

## Install

```bash
python -m pip install "https://github.com/AceDataCloud/ModelProviderLangflow/releases/download/v0.1.9/lfx_acedatacloud_minimax_h3-0.1.9-py3-none-any.whl"
lfx extension list
```

The command installs the standalone wheel from the [GitHub release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.9). Install it in the same Python environment as Langflow 1.12.5 or later, then restart the host. The independent package can coexist with the aggregate. Use the credential-free example flows bundled in `lfx_acedatacloud_minimax_h3/examples/`.

## Connect your application API key

1. Copy your application API key from the Applications console, or create one under **Manage Keys**. When using **Allowed APIs**, allow `/minimax/videos` and `/minimax/tasks`. [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen)
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY`. Save the raw key and bind **Ace Data Cloud API key** on both nodes to the Credential.

## Submit and check a task

The example uses `MiniMax-H3`. The component sends the prompt as a text item in `content`. Set resolution, duration, and aspect ratio in the form. The asynchronous example sends one request to `POST /minimax/videos` and passes the original task ID to **MiniMax H3 Retrieve Task**.

The reader calls `POST /minimax/tasks`. Use the retrieve-only example with the same ID while a task is pending. If submission times out, check your application history for the original task before submitting again. Generation may use Credits. [Application history](https://platform.acedata.cloud/console/usages?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) · [MiniMax H3 API contract](https://docs.acedata.cloud/openapi/minimax.json)

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/minimax-h3_zh_CN.md)
