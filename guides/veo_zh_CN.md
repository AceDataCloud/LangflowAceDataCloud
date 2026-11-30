# Langflow 的 Veo by Ace Data Cloud

Veo 独立包提供 **Veo Generate** 和 **Veo Retrieve Task**，用于文生视频和查询原任务。

进入[完整源码仓库](https://github.com/AceDataCloud/LangflowAceDataCloud)后，在 Langflow 的 Python 环境安装并重启服务。

```bash
python -m pip install ./packages/veo
lfx extension list
```

组件分类为 **Veo by Ace Data Cloud**。安装包内 `lfx_acedatacloud_veo/examples/` 含无密钥的生成与纯查询流程。合集与独立包使用不同的组件 ID，可同时安装。

应用页还没有通用应用时，先点击 **初始化通用应用（Initialize General Application）**。

1. 在 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)复制应用 API Key，或通过 **Manage Keys** 创建。如果启用了 **Allowed APIs**，允许 `/veo/videos` 和 `/veo/tasks`。
2. 在 Langflow 的 **Settings → Global Variables → Add New** 创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**。两个节点的 **Ace Data Cloud API key** 都绑定到该变量。
3. 输入提示词并选择 `veo31-fast`（默认）、`veo31`、`veo3-fast` 或 `veo3`。生成节点向 `POST /veo/videos` 发送 `action=text2video`，示例以 `async=true` 返回任务 ID。
4. 查询节点通过 `POST /veo/tasks` 查询该任务，成功后可在 `media_urls` 中找到视频。若仍在等待，使用纯查询流程查询原任务 ID。提交响应超时则可从请求历史取得 Trace ID，用查询节点恢复任务状态。

提交前查看[当前模型价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)。可在[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)核对原任务。
