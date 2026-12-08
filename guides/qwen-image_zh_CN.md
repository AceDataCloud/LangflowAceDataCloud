# Langflow 的 Qwen Image 独立组件

<img src="https://raw.githubusercontent.com/AceDataCloud/QwenImageDify/17122668ded260cd2ad193bc8841277d8e1554f2/_assets/icon.png" alt="Qwen Image 产品图标" width="64" height="64">

使用提示词生成图片。示例设置图片数量和尺寸。 独立包提供 **Qwen Image Generate** 和 **Qwen Image Retrieve Task**。

## 安装

```bash
python -m pip install "lfx-acedatacloud-qwen-image==0.1.9"
lfx extension list
```

也可以从 GitHub 下载独立 wheel。在 Langflow 1.12.5 或更高版本的同一环境安装，随后重启宿主。独立包和合集可以一起安装。包内的 `lfx_acedatacloud_qwen_image/examples/` 目录提供无密钥示例。[GitHub 正式发行](https://github.com/AceDataCloud/ModelProviderLangflow/releases/tag/v0.1.9)

## 配置密钥

1. 从应用控制台复制应用 API Key，或者在 **Manage Keys** 创建专用密钥。通过 **Allowed APIs** 限制调用时，需要同时允许 `/qwen-image/images` 和 `/qwen-image/tasks`。[应用控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)
2. 在 Langflow 打开 **Settings → Global Variables → Add New**，创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**。保存原始密钥，再将两个节点的 **Ace Data Cloud API key** 绑定到它。

## 提交和回查

示例使用 `qwen-image-3.0`。任务完成后从 `media_urls` 获取 HTTPS 图片。 异步示例向 `POST /qwen-image/images` 提交一次，把返回的任务 ID 交给 **Qwen Image Retrieve Task**。

回查组件向 `POST /qwen-image/tasks` 发送同一 ID。任务还在处理时可用仅查询示例继续查同一 ID。如果提交超时，先从调用历史找原任务再重新提交。生成可能消耗 Credits。[调用历史](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) · [Qwen Image 接口契约](https://docs.acedata.cloud/openapi/qwen-image.json)
