# Langflow 的 Flux Image 独立组件

<img src="https://cdn.acedata.cloud/ogm2oa.png" alt="Flux 产品图标" width="64" height="64">

**Flux Image by Ace Data Cloud** 提供 **Flux Generate** 与 **Flux Retrieve Task**，可在 Langflow 中连接文生图与原任务回查。

## 安装

```bash
python -m pip install "lfx-acedatacloud-flux==0.1.8"
lfx extension list
```

也可以从 [GitHub 正式发行](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.8) 下载独立 wheel。在 Langflow 1.12.5 或更高版本的同一环境安装，随后重启宿主。独立包和合集使用不同组件 ID，可以一起安装。包内附不含密钥的流程示例。

## 配置密钥

1. 从 [应用控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) 复制应用 API Key，或者在 **Manage Keys** 创建专用密钥。使用 **Allowed APIs** 限制调用时，需要同时允许 `/flux/images` 和 `/flux/tasks`。
2. 在 Langflow 打开 **Settings → Global Variables → Add New**，创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，保存原始密钥，再将两个节点的 **Ace Data Cloud API key** 绑定到它。

## 生成和回查

示例使用 `flux-dev`，把提示词、尺寸和数量通过 `POST /flux/images` 提交一次。示例启用 `async=true`，并把返回的原任务 ID 交给回查组件。

回查组件向 `POST /flux/tasks` 发送同一 ID，完成后在 `media_urls` 返回图片。若任务还在处理，可以用包里的仅查询示例继续查同一 ID。如果提交超时，先从 [调用历史](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) 查原任务或 Trace ID。生成可能消耗 Credits。[Flux 接口契约](https://docs.acedata.cloud/openapi/flux.json)
