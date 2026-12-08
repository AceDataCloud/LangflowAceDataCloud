# Ace Data Cloud Langflow 扩展

在运行 Langflow 的 Python 环境安装 `lfx-acedatacloud` 并重启服务，然后在 **Settings → Model Providers** 选择 **Ace Data Cloud**。该发行包也支持现有工作流使用的 Suno、Google Search 等原生组件。

如果要让 Agent 调服务工具，可在 Langflow 的 **MCP Tools** 中直接连接 [Suno MCP](https://github.com/AceDataCloud/MCPs/tree/main/suno) 或 [Google Search MCP](https://github.com/AceDataCloud/MCPs/tree/main/serp)。

[English guide](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/README.md) · [当前模型和价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) · [源码](https://github.com/AceDataCloud/ModelProviderLangflow)

可从 [最新 GitHub Release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/latest) 安装合集或单个服务。[Langflow 官方默认收录](https://github.com/langflow-ai/langflow/pull/15659)仍在审核中。


以下单品从各自服务目录发行，合集保留旧流程的原节点 ID。[Suno](https://github.com/AceDataCloud/MCPs/tree/main/suno/langflow) · [Google Search](https://github.com/AceDataCloud/MCPs/tree/main/serp/langflow) · [ACE Music](https://github.com/AceDataCloud/MCPs/tree/main/acemusic/langflow) · [Seedance](https://github.com/AceDataCloud/MCPs/tree/main/seedance/langflow) · [Face Transform](https://github.com/AceDataCloud/MCPs/tree/main/face/langflow)

## 先按服务名找入口

本扩展提供 **Suno / Seedance / Happy Horse / GPT Image / Nano Banana … by Ace Data Cloud** 独立节点；生成和查询分开。可在组件搜索直接输入服务名，不必先知道Ace。图标按音频、视频和图片分类。现有`ext:ace_data_cloud:<Class>@official`流程ID不变。

- [Suno：音乐与音频](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/guides/suno_zh_CN.md)
- [Seedance：视频](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/guides/seedance_zh_CN.md)
- [Happy Horse：视频](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/guides/happy-horse_zh_CN.md)
- [GPT Image：图片](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/guides/gpt-image_zh_CN.md)
- [Nano Banana：图片](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/guides/nano-banana_zh_CN.md)

这些集成由 Ace Data Cloud 提供，不冒充原服务官方插件。下方历史截图保留原日期、宿主版本和旧标签。

## 1. 安装扩展

### 只安装一个服务

> **PyPI 状态（2026-11-07已核验）：** 合集及五个独立服务包均已发布0.1.4。可按下方精确PyPI包名/版本安装，也可继续使用原GitHub Release wheel。

[MiniMax H3](https://pypi.org/project/lfx-acedatacloud-minimax-h3/0.1.9/) 和 [Kling](https://pypi.org/project/lfx-acedatacloud-kling/0.1.9/) 0.1.9 已发布到 PyPI，也可继续使用 GitHub Release wheel。

| 服务 | 发行包 | 在 Langflow 同一 Python 环境安装 |
| --- | --- | --- |
| Suno | `lfx-acedatacloud-suno` | `python -m pip install "lfx-acedatacloud-suno==0.1.4"` |
| Seedance | `lfx-acedatacloud-seedance` | `python -m pip install "lfx-acedatacloud-seedance==0.1.4"` |
| HappyHorse | `lfx-acedatacloud-happyhorse` | `python -m pip install "lfx-acedatacloud-happyhorse==0.1.4"` |
| GPT Image | `lfx-acedatacloud-gpt-image` | `python -m pip install "lfx-acedatacloud-gpt-image==0.1.4"` |
| Nano Banana | `lfx-acedatacloud-nano-banana` | `python -m pip install "lfx-acedatacloud-nano-banana==0.1.4"` |
| Flux Image | `lfx-acedatacloud-flux` | `python -m pip install "lfx-acedatacloud-flux==0.1.8"` |
| Fish Audio | `lfx-acedatacloud-fish-audio` | `python -m pip install "lfx-acedatacloud-fish-audio==0.1.9"` |
| Qwen Image | `lfx-acedatacloud-qwen-image` | `python -m pip install "lfx-acedatacloud-qwen-image==0.1.9"` |
| Grok Video | `lfx-acedatacloud-grok-video` | `python -m pip install "lfx-acedatacloud-grok-video==0.1.9"` |
| MiniMax H3 | `lfx-acedatacloud-minimax-h3` | `python -m pip install "lfx-acedatacloud-minimax-h3==0.1.9"` |
| Kling | `lfx-acedatacloud-kling` | `python -m pip install "lfx-acedatacloud-kling==0.1.9"` |
| Veo | `lfx-acedatacloud-veo` | `python -m pip install "lfx-acedatacloud-veo==0.1.13"` |
| Google Search | `lfx-acedatacloud-google-search` | `python -m pip install "lfx-acedatacloud-google-search==0.1.10"` |
| Hailuo | `lfx-acedatacloud-hailuo` | `python -m pip install "lfx-acedatacloud-hailuo==0.1.12"` |

异步服务包注册 Generate 和 Retrieve Task，分类为 **服务名 by Ace Data Cloud**，不安装完整合集、不注册聊天 Provider；ACE Music 另有 Assets，Google Search 只有一个同步节点。安装后重启服务器。每个 wheel 的 Python 包内 `examples/` 附无 Key 流程。

生成与查询说明见 [Veo](guides/veo_zh_CN.md)、[Midjourney](guides/midjourney_zh_CN.md)、[Seedream](guides/seedream_zh_CN.md)、[Wan](guides/wan_zh_CN.md)指南，以及 [Google Search 同步搜索](guides/google-search_zh_CN.md)。

独立服务流程使用 `ext:ace_<service>:*` ID；仓库根目录的原示例仍使用合集 `ext:ace_data_cloud:*` ID，需安装合集。独立包可共存；与合集共存时保留两个分类和原保存流 ID，不自动迁移节点。

### 安装合集与原生聊天 Provider

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install "langflow==1.12.6" lfx-acedatacloud
lfx extension list
langflow run
```

[最新 GitHub Release](https://github.com/AceDataCloud/ModelProviderLangflow/releases/latest) 同时提供合集与公开独立发行包的 wheel 和源码归档。下载后在运行 Langflow 的 Python 环境安装并重启。模型供应商位于 **Settings → Model Providers**，服务节点位于 **Components → Ace Data Cloud**。

![Langflow 1.12.5 历史组件分类截图](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/04-service-components.png)

## 2. 获取权限正确的 API Key

1. 登录 [Ace Data Cloud → 我的应用](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)，打开 **General application（通用应用）**。通用应用 Key 可用于账号有权使用的多个服务；服务专用 Key 仅限对应服务。
2. 复用当前 Key 时，点击下图 **①复制**。要单独给 Langflow 创建 Key，点击 **②Manage Keys（管理密钥）→ Create（创建）**。

![复制当前 Key 或进入管理密钥](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/get-api-key-en.png)

3. 填名称，例如 `Langflow tutorial`，按需设置过期时间、用量与 **Allowed APIs（允许的 API）**，点击 **Create**，再回到列表或应用卡片复制 token。

4. 首次付费调用前检查服务权限、当前价格和余额。若启用 **Allowed APIs**，GPT Image 需要 `/openai/images/generations` 和 `/openai/tasks`；对话模型需要 `/v1/models` 和 `/v1/chat/completions`。只复制 token 本身，不加 `Bearer `，不用平台管理 token，也不把 Key 写进提示词、流程 JSON 或截图。

## 3. 在 Langflow 中保存凭据

点击右上角头像 → **Settings → Global Variables → Add New**。**Type** 选 **Credential**，**Name** 填 `ACEDATACLOUD_API_KEY`，在 **Value** 粘贴 Key，然后点 **Save Variable**。保存后的值会打码。

![尚未输入 Key 的 Create Variable 对话框](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/17-create-credential.png)

![凭据型全局变量保存后被打码](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/18-saved-credential.png)

同一个变量也会连接模型 Provider。进入 **Settings → Model Providers → Ace Data Cloud**，确认 API Key 已连接。已发布的 0.1.2 包仍使用旧版 84 个 ID 过滤。本次 0.1.3 源码改为从当前公开对话目录与此 Key 可见模型取交集；0.1.3 正式发布后，新文本模型无需等待扩展再次发版。打开想使用的具体模型。

![Langflow 设置中的 Ace Data Cloud 模型 Provider](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/26-model-provider-settings.png)

![已连接并打码的 Provider 凭据及模型列表](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/27-model-provider-detail.png)

每个服务节点的 **Ace Data Cloud API key** 字段都有地球图标；点击后选择 `ACEDATACLOUD_API_KEY`。GPT Image 首跑流程的 Generate 和 Retrieve Task **都要绑定**。流程保存的是变量名，Key 值存放在 Langflow 的 Credential 全局变量中。分享导出的流程前仍要检查是否混入明文密钥。实测 Langflow 1.12.5 在 `LANGFLOW_REMOVE_API_KEYS=true` 时也会在重新加载时去掉此字段的全局变量引用；要持久绑定请使用默认设置，并重载流程确认引用仍在。

## 4. 首次调用对话模型

在 Projects 页面点 **Upload a flow**，选择 [`examples/chat_model.json`](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/chat_model.json)。流程把 **Ace Data Cloud → `gpt-4.1-mini`** 的 Language Model 连到 Chat Output，固定输入为 `Reply with exactly OK.`。API Key 覆盖字段留空，使用上一步配置的 Provider 凭据。只点击一次 Chat Output 的 **Run component** 三角按钮，再查看输出或 **Traces**。

![可导入的对话模型最小流程](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/31-chat-model-flow.png)

真实测试返回 `OK`，输入 11 tokens、输出 5 tokens。流程追踪与一条对应的 Credits 用量记录均已读回。你的结果和费用取决于当前模型与账号。

![Langflow Traces 中的真实模型结果](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/33-chat-model-trace.png)

## 5. 生成一张 GPT Image，只查询同一个任务

上传 [`examples/gpt_image.json`](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/gpt_image.json)。Langflow 1.12.5 成功导入该无密钥文件，显示三节点路径：

![Projects 页面显示无密钥流程上传成功](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/12-import-result.png)

**GPT Image Generate → GPT Image Retrieve Task → Chat Output**

![实际导入的 GPT Image 流程与两条连线](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/13-imported-gpt-image-flow.png)

在两个 Ace 节点都绑定 `ACEDATACLOUD_API_KEY`。示例已填好以下首跑参数，其他参数留空：

| 字段 | 值 |
| --- | --- |
| Prompt | `A single blue paper sphere on a plain cream background, clean studio photograph, no text.` |
| Model | `gpt-image-2` |
| Size | `1024x1024` |
| Quality | `low` |
| Image count | `1` |
| Additional route parameters | `{"async": true}` |
| Retrieve Task → Wait up to seconds | `240` |

在编辑器选中 Generate → **Parameters**，对 **Additional route parameters** 点 **Add**，即可看到预填的 `async=true`。提交接口会尽快返回任务 ID，不必等媒体全部生成。

![Langflow 0.1.1 实际界面中的 async true 参数](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/41-async-first-run.png)

只点击 **Chat Output** 的 **Run component 一次**。Generate 只提交一次付费任务，并请求尽快返回任务 ID；返回的 `task_id` 已连到 Retrieve Task 的 **Submitted task** 输入。查询节点仅调用 `/openai/tasks`，最多等待 240 秒，始终查询同一任务 ID。流程变绿不能单独证明媒体任务已经完成。

![一次完成的 Langflow 运行及打码凭据引用](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/21-gpt-image-run.png)

![Flow Activity 中的一次成功运行](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/22-run-traces.png)

真实测试返回 `status=succeeded`、`success=true`、任务 ID `ac4ffabb-ada6-4689-b275-7e9f9928493a` 和一个 PNG 链接。该媒体已通过 HTTPS 打开，响应为 `200 image/png`。

![Langflow Traces 中的真实任务结果](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/25-task-output.png)

![该任务生成的图片](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/38-generated-image.png)

如果状态仍是 `pending`，**不要重跑生成流程**，否则会再次提交付费任务。导入 [`examples/retrieve_only/gpt_image.json`](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/gpt_image.json)，绑定同一个 Credential 变量，在 **Task ID** 粘贴原任务 ID，然后运行 Chat Output。这个流程没有生成节点；直到任务结束前，只重复运行此查询流程。

如果提交超时但服务已接收，先查 Usage History，不要再提交。GPT Image、Midjourney、Veo 的任务查询组件还可在未返回任务 ID 时用请求历史中的 **Trace ID** 找回任务；其他服务可从原用量记录找任务 ID，或带 trace ID 联系支持。只查询找回的任务，不要为了解状态而重新生成。

![真实 Midjourney 任务通过 Trace ID 在独立 Langflow 查询流程中找回](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/39-trace-recovery.png)

![只查询原任务 ID 的独立流程](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/34-retrieve-only.png)

![没有生成节点的独立查询流程完成运行](https://raw.githubusercontent.com/AceDataCloud/ModelProviderLangflow/v0.1.4/_assets/tutorial/35-retrieve-only-run.png)

## 6. 核对费用

到 [Ace Data Cloud → Usage History](https://platform.acedata.cloud/console/usages?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen) 按 API、Key 和时间过滤，对照任务或 trace ID。本次 GPT Image 测试的 trace ID 为 `813ac552-4724-4d05-8b17-3c93534fbed6`；平台对该 trace 只查到**一条** HTTP 200 用量记录，扣除 **0.099 Credits**。Langflow 的任务输出也显示 `cost.amount=0.099`、货币为 `credit`。这是该次测试的证据，并非永久价格；如需换算 USD，应读取你当前套餐的单价。

对话模型示例对应一条 `gpt-4.1-mini` 用量记录，共 16 tokens，扣除 `0.0000234636021` Credits。[脱敏验证记录](https://github.com/AceDataCloud/ModelProviderLangflow/tree/v0.1.4/tests/evidence/) 分别保存任务、媒体、导入和账单读回。

## 其他服务示例

下表每个文件都是无密钥的首跑流程。异步服务旁的 `retrieve_only` 文件只查询已有任务 ID，不再次提交生成。每个命名组件实现所列首跑动作，并提供仅允许该公开接口字段的 **Additional route parameters**。当前版本聚焦这些入口，不宣称覆盖底层 API 的全部高级操作。

15 个异步首跑流程及新添加的媒体组件预填 `{"async": true}`，使查询组件能尽快收到任务 ID。Fish Audio 不设置该选项时也可能同步完成；已完成的结果会直接通过其查询节点，不会再次发 API 请求。

每项的公开接口路径、默认值和验证级别见 [能力清单](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/CAPABILITIES_zh_CN.md)。

| 服务 | 首跑动作 | 导入流程 | 任务查询 |
| --- | --- | --- | --- |
| GPT Image | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/gpt_image.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/gpt_image.json) |
| Suno | 生成纯音乐 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/suno.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/suno.json) |
| Seedance | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/seedance.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/seedance.json) |
| Fish Audio | 文本转语音 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/fish_audio.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/fish_audio.json) |
| Seedream | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/seedream.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/seedream.json) |
| Happy Horse | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/happy_horse.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/happy_horse.json) |
| Qwen Image | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/qwen_image.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/qwen_image.json) |
| Veo | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/veo.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/veo.json) |
| Google Search | 网页搜索，同步返回 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.10/examples/google_search.json) | 无任务 ID |
| Grok Video | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/grok.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/grok.json) |
| Face Transform | [七个独立操作，需有权限的应用密钥](guides/face-transform.md) | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/face_transform.json) | 异步换脸可返回待处理任务 ID |
| Midjourney | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/midjourney.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/midjourney.json) |
| Flux | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/flux.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/flux.json) |
| MiniMax H3 | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/minimax_h3.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/minimax_h3.json) |
| Wan | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/wan.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/wan.json) |
| Kling | 文生视频 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/kling.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/kling.json) |
| Nano Banana | 生成一张图 | [流程](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/nano_banana.json) | [查询](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/examples/retrieve_only/nano_banana.json) |

18 个首跑 JSON（1 个模型 + 17 个服务）和 15 个独立查询 JSON 全部已在 Langflow 1.12.5 导入。15 个查询组件先复用了已有完成任务，没有再次生成。随后其余 14 个媒体 Component 类各自仅新发一次付费请求：14 项任务全部完成，首媒体链接均为 HTTP 200，每项各匹配一条 Credits 用量；合计扣费 19.302232 Credits，见[逐服务脱敏证据](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/tests/evidence/media-generation-live.json)。Midjourney 与 Grok 的原同步提交在服务接收后发生客户端超时；两项均从账单记录找回原任务并完成，未重发付费生成。GPT Image 与对话模型已验证完整导入 UI 流程；其他服务已导入 flow 并真实调用组件方法，但不把它们称为完整 UI 图执行已验证。

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| 找不到组件分组 | 确认装在 Langflow 的 Python 环境，运行 `lfx extension list`，然后重启服务。 |
| 找不到 Provider 或模型列表为空 | 检查 **Settings → Model Providers**、Credential 全局变量、`/v1/models` 权限与目标模型开关。 |
| 401 或 403 | 核对应用 API Key、Allowed APIs、服务开通、有效期和余额；Key 输入框不要加 `Bearer `。 |
| 400 | 核对准确模型、动作、时长、尺寸及附加参数。组件会固定各首跑动作的公开接口路径。 |
| `pending` 或无媒体 | 用独立查询流程查询同一任务 ID，不要通过重跑 Generate 轮询。 |
| 429 | 等待并降低并发，不要启用自动付费重试。 |
| 超时或 5xx | 先查请求历史与原任务状态，再判断是否需要新提交。支持时可用任务查询组件的 Trace ID 字段。给支持团队提供任务或 trace ID，不提供 Key。 |

## 隐私、范围与开发

扩展把选定输入和 Bearer token 发往 `https://api.acedata.cloud`。密钥应存放在 Langflow 的 Credential 全局变量中。持有生成媒体链接的人可能访问对应产物，分享流程与输出时请留意。扩展本身免费；API 调用遵循当前服务价格与账号余额。参见 [隐私说明](https://github.com/AceDataCloud/ModelProviderLangflow/blob/v0.1.4/PRIVACY.md)、[问题反馈](https://github.com/AceDataCloud/ModelProviderLangflow/issues) 或 dev@acedata.cloud。

开发或审核命令：

```bash
uv pip install -e .
lfx extension validate src/lfx_acedatacloud --execute-imports
pytest -q tests
python -m build
```

Manifest 使用公开的 `BUNDLE_API_VERSION=1`，Provider 和组件 ID 独立，在 Langflow 1.12.5 上验证。包可安装、Langflow 上游接纳、默认集成和各服务真实完成应分开记录。
