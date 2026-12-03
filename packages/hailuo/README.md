# Hailuo by Ace Data Cloud for Langflow

![Hailuo service icon](https://cdn.acedata.cloud/0qg4gp.png)

Use the independent Hailuo Generate and Retrieve Task components with Langflow 1.12.5 or later. Ace Data Cloud provides this integration; endorsement by the service owner is not implied. The node uses Langflow's standard video icon.

## Install

Install the wheel from the [Hailuo 0.1.11 GitHub release](https://github.com/AceDataCloud/LangflowAceDataCloud/releases/tag/hailuo-v0.1.11). PyPI publication remains pending. From a complete [source checkout](https://github.com/AceDataCloud/LangflowAceDataCloud), run:

```bash
python -m pip install ./packages/hailuo
lfx extension list
```

Restart the Langflow server. Search for **Hailuo by Ace Data Cloud** under Components. The standalone wheel includes `hailuo.json` and `retrieve_only/hailuo.json` without credentials. It can coexist with the aggregate; saved-flow IDs remain separate. The published aggregate 0.1.10 and its [upstream submission](https://github.com/langflow-ai/langflow/pull/15659) predate this Hailuo component. Hailuo's official inclusion is a separate review gate.

## Connect your application API key

1. Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen), copy an application API key, or use **Manage Keys** to create a dedicated one. Confirm Hailuo access, the current price and balance. If **Allowed APIs** is restricted, allow `/hailuo/videos` and `/hailuo/tasks`.
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY`, then bind it to the API key field on both nodes. Keep the token out of prompts and exported flows.

## Generate and retrieve

Enter a prompt. The model defaults to `minimax-t2v`; `minimax-i2v` and `minimax-i2v-director` also require **First image URL**. Generate sends the public `action=generate` with `async=true` once; optional `callback_url` and `async` are available in Additional route parameters. No other action or model is accepted by this component.

Connect Generate to Retrieve Task, or import the retrieve-only flow and enter the original task ID. A pending task is not a completed video. A terminal response without a video URL returns `incomplete`, not success. Verify the video and match its task or trace to [Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen). If a submission times out, check request history before submitting again; generation is not automatically retried.

[Public API contract](https://docs.acedata.cloud/openapi/hailuo.json) · [简体中文](https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/hailuo_zh_CN.md)
