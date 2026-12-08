# Kling by Ace Data Cloud for Langflow

Install in Langflow's Python environment:

```bash
python -m pip install lfx-acedatacloud-kling
```

<img src="https://cdn.acedata.cloud/qpbbbb.jpg" alt="Kling product artwork" width="64" height="64">

Submit a text-to-video workflow with Kling and check its result. The independent package provides **Kling Generate** and **Kling Retrieve Task**.

## Install

```bash
python -m pip install "https://github.com/AceDataCloud/ModelProviderLangflow/releases/download/v0.1.9/lfx_acedatacloud_kling-0.1.9-py3-none-any.whl"
lfx extension list
```

The command installs the standalone wheel from the [GitHub release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.9). Install it in the same Python environment as Langflow 1.12.5 or later, then restart the host. The independent package can coexist with the aggregate. Use the credential-free example flows bundled in `lfx_acedatacloud_kling/examples/`.

## Connect your application API key

1. Copy your application API key from the Applications console, or create one under **Manage Keys**. When using **Allowed APIs**, allow `/kling/videos` and `/kling/tasks`. [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen)
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY`. Save the raw key and bind **Ace Data Cloud API key** on both nodes to the Credential.

## Submit and check a task

The example selects `kling-v3-turbo` and sends `action=text2video`. The form allows the documented mode, duration, and aspect ratio. The asynchronous example sends one request to `POST /kling/videos` and passes the original task ID to **Kling Retrieve Task**.

The reader calls `POST /kling/tasks`. Use the retrieve-only example with the same ID while a task is pending. If submission times out, check your application history for the original task before submitting again. Generation may use Credits. [Application history](https://platform.acedata.cloud/console/usages?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) · [Kling API contract](https://docs.acedata.cloud/openapi/kling.json)

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/kling_zh_CN.md)
