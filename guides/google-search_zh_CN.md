# Langflow 的 Google Search by Ace Data Cloud

Google Search 独立包提供一个搜索节点，支持网页、图片、新闻、地图、地点和视频六类结果。集成由 Ace Data Cloud 提供，节点使用 Langflow 的标准搜索图标。

在 Langflow 的 Python 环境安装 0.1.10，然后重启服务。

```bash
python -m pip install "lfx-acedatacloud-google-search==0.1.10"
lfx extension list
```

组件分类为 **Google Search by Ace Data Cloud**。安装包内 `lfx_acedatacloud_google_search/examples/google_search.json` 是无密钥示例。合集与独立包使用不同的组件 ID，可同时安装；已发布合集 0.1.10 早于独立包的参数校验更新。

1. 在 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)复制应用 API Key，或通过 **Manage Keys** 创建。如果启用了 **Allowed APIs**，允许 `/serp/google`。
2. 在 Langflow 的 **Settings → Global Variables → Add New** 创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，并在节点的 **Ace Data Cloud API key** 中绑定该变量。
3. 输入关键词并选择搜索类型。示例返回第 1 页的 3 条网页结果。可通过 **Country**、**Language** 调整本地化，通过附加参数为图片指定 `image_size`，或为网页和新闻指定 `range`。
4. 节点向 `POST /serp/google` 发送一次同步请求。网页搜索结果在 Langflow Data 的 `result.organic` 中，其他搜索类型有各自的结果字段。

关键词须为 1–2048 字符，**Results** 和 **Page** 为 1–100 的整数，国家和语言代码不超过 32 字符。`range` 可使用 `h`、`d`、`w`、`m`、`y` 或对应的 `qdr:` 写法；图片搜索的 `image_size` 可选 `large`、`medium`、`icon`、`2mp`、`4mp`、`6mp`、`8mp`、`10mp`、`12mp`、`15mp`、`20mp`、`40mp`、`70mp`。无效值会在发出请求前提示。

运行前查看[当前价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)，可在[用量记录](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)核对。
