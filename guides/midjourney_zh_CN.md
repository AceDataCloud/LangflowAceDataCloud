# Langflow 的 Midjourney by Ace Data Cloud

![Midjourney](https://cdn.acedata.cloud/wto43b.png)

Midjourney 独立包为 Langflow 1.12.5 及以上版本提供 **Midjourney Generate** 和 **Midjourney Retrieve Task**，用于从文本生成图片和查询原任务。

## 安装

请在 Langflow 使用的 Python 环境中安装公开 wheel。运行节点时，需要已有 Midjourney API 访问权限的 Ace Data Cloud 应用密钥。

```bash
python -m pip install "https://github.com/AceDataCloud/ModelProviderLangflow/releases/download/midjourney-v0.1.9/lfx_acedatacloud_midjourney-0.1.9-py3-none-any.whl"
lfx extension list
```

重启 Langflow，在组件面板找到 **Midjourney by Ace Data Cloud**。安装包的 `lfx_acedatacloud_midjourney/examples/` 下有两份不含凭据的流程。导入 `midjourney.json` 可生成并查询，导入 `retrieve_only/midjourney.json` 可查询已有任务。

## 绑定应用 API Key

1. 在 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)打开已开通 Midjourney API 访问权限的应用。复制应用 API Key，或通过 **Manage Keys** 创建专用密钥。如果启用了 **Allowed APIs**，允许 `/midjourney/imagine` 和 `/midjourney/tasks`。
2. 在 **Settings → Global Variables → Add New** 创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，保存原始 token。两个节点的 **Ace Data Cloud API key** 都绑定到该变量。

## 生成与查询

输入提示词并运行一次生成流程。示例填写版本 `8.2`、模式 `fast`，并在提示词末尾加 `--ar 1:1`。生成节点发送 `action=generate` 和 `async=true`，将返回的任务 ID 交给已连接的查询节点。

查询节点通过 `POST /midjourney/tasks` 查询原任务 ID，成功后可在 `media_urls` 中找到图片链接。如果任务仍在处理，使用纯查询流程查询原任务 ID。若提交响应超时，可从请求历史复制 **Trace ID** 并填入查询节点。

提交前查看[当前模型价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)。可在[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)中核对原任务或 Trace ID。

[API 定义](https://platform.acedata.cloud/api/v1/services/midjourney/?lang=en) · [English](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/midjourney.md)
