# Langflow 的 MiniMax H3 独立组件

<img src="https://cdn.acedata.cloud/2440b75bb8.png" alt="MiniMax H3 产品图标" width="64" height="64">

通过 MiniMax H3 从文本生成视频。 独立包提供 **MiniMax H3 Generate** 和 **MiniMax H3 Retrieve Task**。

## 安装

```bash
python -m pip install "https://github.com/AceDataCloud/ModelProviderLangflow/releases/download/v0.1.9/lfx_acedatacloud_minimax_h3-0.1.9-py3-none-any.whl"
lfx extension list
```

当前从 GitHub 正式发行安装独立 wheel。在 Langflow 1.12.5 或更高版本的同一环境安装，随后重启宿主。独立包和合集可以一起安装。包内的 `lfx_acedatacloud_minimax_h3/examples/` 目录提供无密钥示例。[GitHub 正式发行](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.9)

## 配置密钥

1. 从应用控制台复制应用 API Key，或者在 **Manage Keys** 创建专用密钥。通过 **Allowed APIs** 限制调用时，需要同时允许 `/minimax/videos` 和 `/minimax/tasks`。[应用控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)
2. 在 Langflow 打开 **Settings → Global Variables → Add New**，创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**。保存原始密钥，再将两个节点的 **Ace Data Cloud API key** 绑定到它。

## 提交和回查

示例使用 `MiniMax-H3`。组件将提示词放入 `content` 的文本项，分辨率、时长和比例在表单设置。 异步示例向 `POST /minimax/videos` 提交一次，把返回的任务 ID 交给 **MiniMax H3 Retrieve Task**。

回查组件向 `POST /minimax/tasks` 发送同一 ID。任务还在处理时可用仅查询示例继续查同一 ID。如果提交超时，先从调用历史找原任务再重新提交。生成可能消耗 Credits。[调用历史](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) · [MiniMax H3 接口契约](https://docs.acedata.cloud/openapi/minimax.json)
