# Hailuo by Ace Data Cloud 的 Langflow 组件

![Hailuo 服务图标](https://cdn.acedata.cloud/0qg4gp.png)

在 Langflow 1.12.5 或更高版本中使用独立的 Hailuo Generate 与 Retrieve Task 组件。本集成由 Ace Data Cloud 提供，不代表服务方背书；节点采用 Langflow 的标准视频图标。

## 安装

可从 [Hailuo 0.1.11 GitHub 发行页](https://github.com/AceDataCloud/LangflowAceDataCloud/releases/tag/hailuo-v0.1.11)安装 wheel；PyPI 发布仍待完成。也可在完整[源码目录](https://github.com/AceDataCloud/LangflowAceDataCloud)执行：

```bash
python -m pip install ./packages/hailuo
lfx extension list
```

重启 Langflow，在 Components 中搜索 **Hailuo by Ace Data Cloud**。独立 wheel 内含不带密钥的 `hailuo.json` 和 `retrieve_only/hailuo.json`，可与合集共存，保存的流程 ID 互不替换。已发布的合集 0.1.10 及其[上游投稿](https://github.com/langflow-ai/langflow/pull/15659)早于本组件；Hailuo 的官方收录需单独审核。

## 连接应用 API Key

1. 登录[应用页面](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)，复制应用 API Key，或通过 **Manage Keys** 新建专用密钥。确认 Hailuo 服务权限、当前价格和余额；若限制 **Allowed APIs**，需包含 `/hailuo/videos` 和 `/hailuo/tasks`。
2. 在 Langflow 的 **Settings → Global Variables → Add New** 中创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，并分别绑定到两个节点。不要把密钥写入提示词或导出的流程。

## 生成与查询

输入提示词，默认模型为 `minimax-t2v`；使用 `minimax-i2v` 或 `minimax-i2v-director` 时还必须提供 **First image URL**。Generate 固定发送公开的 `action=generate`，示例以 `async=true` 提交一次；Additional route parameters 可设置 `callback_url` 和 `async`。本组件不接受其他动作或模型。

将 Generate 连接到 Retrieve Task，或导入仅查询流程并填入原任务 ID。等待中不表示视频完成；终态缺少视频 URL 时返回 `incomplete`，不会标为成功。核对视频，并用任务或 trace ID 对照[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)。提交超时后先查请求记录，再决定是否重新提交；组件不会自动重试生成。

[公开 API 合同](https://docs.acedata.cloud/openapi/hailuo.json) · [English](https://github.com/AceDataCloud/LangflowAceDataCloud/blob/main/guides/hailuo.md)
