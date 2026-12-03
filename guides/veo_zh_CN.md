# Langflow 的 Veo by Ace Data Cloud

Veo 独立包提供 **Veo Generate** 和 **Veo Retrieve Task**，用于文生视频、首尾帧图生视频、参考图生成和查询原任务。集成由 Ace Data Cloud 提供，节点使用 Langflow 的标准视频图标。

在 Langflow 的 Python 环境安装 0.1.13，然后重启服务。

```bash
python -m pip install "lfx-acedatacloud-veo==0.1.13"
lfx extension list
```

组件分类为 **Veo by Ace Data Cloud**。安装包内 `lfx_acedatacloud_veo/examples/` 含无密钥的生成与纯查询流程。合集与独立包使用不同的组件 ID，可同时安装。已发布的合集 0.1.10 早于本次图生能力；请使用独立包 0.1.13。

1. 在 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)复制应用 API Key，或通过 **Manage Keys** 创建。如果启用了 **Allowed APIs**，允许 `/veo/videos` 和 `/veo/tasks`。
2. 在 Langflow 的 **Settings → Global Variables → Add New** 创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**。两个节点的 **Ace Data Cloud API key** 都绑定到该变量。
3. 默认 `text2video` 使用 `veo31-fast`，必须填写提示词。选 `image2video` 时添加 1 张首帧或 2 张首尾帧图；选 `ingredients2video` 时添加 1–3 张参考图，该模式固定使用 `veo31-fast-ingredients`。图片地址须为不含账号密码的可访问 HTTP(S) URL；图生模式的提示词可选。
4. 生成节点只向 `POST /veo/videos` 提交一次；示例以 `async=true` 返回任务 ID。**Additional route parameters** 可填写 `resolution`、`translation`、`async` 和 `callback_url`；4K 仅支持 `text2video` 加 `veo31`。本组件尚未提供 `/veo/upsample`、`/veo/extend`、`/veo/objects` 和 `/veo/reshoot`。
5. 查询节点通过 `POST /veo/tasks` 查询原任务，成功后可在 `media_urls` 中找到视频；终态缺少视频时显示 `incomplete`。若仍在等待，使用纯查询流程查询原任务 ID；提交响应超时可用请求历史中的 Trace ID 查询。不要为了查看进度重复运行生成节点，每次提交可能计费。

提交前查看[当前模型价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)。可在[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)核对原任务。
