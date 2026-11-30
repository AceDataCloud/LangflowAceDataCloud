# Langflow 的 Google Search by Ace Data Cloud

Google Search 独立包提供一个搜索节点，支持网页、图片、新闻、地图、地点和视频六类结果。

进入[完整源码仓库](https://github.com/AceDataCloud/LangflowAceDataCloud)后，在 Langflow 的 Python 环境安装并重启服务。

```bash
python -m pip install ./packages/google-search
lfx extension list
```

组件分类为 **Google Search by Ace Data Cloud**。安装包内 `lfx_acedatacloud_google_search/examples/google_search.json` 是无密钥示例。合集与独立包使用不同的组件 ID，可同时安装。

应用页还没有通用应用时，先点击 **初始化通用应用（Initialize General Application）**。

1. 在 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)复制应用 API Key，或通过 **Manage Keys** 创建。如果启用了 **Allowed APIs**，允许 `/serp/google`。
2. 在 Langflow 的 **Settings → Global Variables → Add New** 创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，并在节点的 **Ace Data Cloud API key** 中绑定该变量。
3. 输入关键词并选择搜索类型。示例返回第 1 页的 3 条网页结果。可通过 **Country**、**Language** 调整本地化，通过附加参数为图片指定 `image_size`，或为网页和新闻指定 `range`。
4. 节点向 `POST /serp/google` 发送一次同步请求。网页搜索结果在 Langflow Data 的 `result.organic` 中，其他搜索类型有各自的结果字段。

运行前查看[当前价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)，可在[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)核对。
