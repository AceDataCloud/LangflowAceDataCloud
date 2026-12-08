# 已实现的 API 范围

以下画布操作来自独立服务包或 1.x 的可选 legacy 兼容包。默认安装 1.x 只注册聊天模型供应商。

下表只说明本扩展实现的**首跑动作**，不代表 Ace Data Cloud API 的全部能力。公开接口和参数参考 Ace API 指南及 [Ace Data Cloud 已投稿的 Dify 插件](https://github.com/orgs/AceDataCloud/repositories?q=Dify)，并于 2026 年 10 月 9 日复核。每个组件固定公开接口路径；`extra_parameters` 仅接受 [`specs.py`](src/lfx_acedatacloud/specs.py) 中列出的字段。

| 服务 | 首跑操作 | 提交接口 | 任务接口 | 组件验证 |
| --- | --- | --- | --- | --- |
| GPT Image | `gpt-image-2` 低画质、1 张 1024×1024 图片 | `/openai/images/generations` | `/openai/tasks` | 新提交、完成、媒体、账单 |
| Suno | `chirp-v6` 短纯音乐 | `/suno/audios` | `/suno/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Seedance | 文本转 `doubao-seedance-2-0-mini-260615` 480p 无声视频 | `/seedance/videos` | `/seedance/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Fish Audio | `s2-pro` MP3 语音；模型放在请求头 | `/fish/tts` | 异步时 `/fish/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Seedream | `doubao-seedream-5-0-lite-260128`、2K 图片 | `/seedream/images` | `/seedream/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Happy Horse | `happyhorse-1.1-t2v` 3 秒视频 | `/happyhorse/videos` | `/happyhorse/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Qwen Image | `qwen-image-3.0` 图片 | `/qwen-image/images` | `/qwen-image/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Veo | `veo31-fast` 文生视频 | `/veo/videos` | `/veo/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Google Search | 返回 3 条网页结果 | `/serp/google` | 同步 | 新调用和账单 |
| Grok Video | `grok-imagine-video-1.5-fast:reverse`、480p 视频 | `/grok/videos` | `/grok/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Face Transform | 人脸关键点分析；动作选择器另映射 6 个公开人脸接口 | 首跑 `/face/analyze` | 同步 | 新关键点调用和账单 |
| Midjourney | 8.2 版 fast 模式图片 | `/midjourney/imagine` | `/midjourney/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Flux | `flux-dev`、1024×1024 图片 | `/flux/images` | `/flux/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| MiniMax H3 | `MiniMax-H3` 视频；文本转换为 content 数组 | `/minimax/videos` | `/minimax/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Wan | `wan3.0-video`、720P、关闭音频的文生视频 | `/wan/videos` | `/wan/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Kling | `kling-v3-turbo` 标准模式文生视频 | `/kling/videos` | `/kling/tasks` | 新组件调用、完成、媒体 200、唯一账单 |
| Hailuo | `generate` 文本或首图生成视频 | `/hailuo/videos` | `/hailuo/tasks` | 安装后的 LFX 流程与隔离夹具；未新增生产调用或账单 |
| Nano Banana | `nano-banana-2-lite`、1K 图片 | `/nano-banana/images` | `/nano-banana/tasks` | 新组件调用、完成、媒体 200、唯一账单 |

模型 Provider 固定使用 Ace Data Cloud 的 OpenAI 兼容 `/v1` 接口，注册 `ChatAceDataCloud`，内置 5 条已知首选模型，并在用户连接 Key 后取当前公开 `type=chat` 目录与鉴权 `/v1/models` 的交集。实际调用模型必须提供 Key。新文本对话模型无需扩展发版即可进入列表；图像生成变体与 embedding 模型不会误入。公开目录没有逐模型的工具调用能力声明，因此 Provider 暂不向 Langflow Agent 选择器宣称支持工具调用。Chat Completions 不自动重试。`gpt-4.1-mini` 已完成真实 Langflow 流程，返回 16 tokens，并匹配到 Credits 用量记录。

已发布合集 0.1.10 的 15 类异步服务分别有 Generate 和 Retrieve Task 组件；源码新增第 16 类 Hailuo，终态缺少视频 URL 时返回 `incomplete`。首跑 flow 预填 `{"async": true}`，以尽快返回任务 ID。Generate 只发一次 HTTP 请求，不自动重试；Retrieve Task 仅访问对应 `/tasks`，可接收生成结果或已有任务 ID。GPT Image、Midjourney、Veo 还支持用 trace ID 只读查询。Fish Audio 若同步完成，则已完成结果直接通过查询节点，不再调用 API。只有 `succeeded` 才显示媒体链接，等待中不算完成；纯查询示例均不含生成节点。

编辑、续写、批量查询、声音管理、视频口型同步等高级动作，以及关键点之外的人脸动作，**尚未全部配有独立首跑流程和真实测试**，不能宣称已在 Langflow 全面支持。Hailuo 是后续新增的独立包，已发布的合集 0.1.10 早于该组件；Luma 和 Producer 仍未纳入本包。

Veo 独立包 0.1.13 支持首尾帧和参考图，并用模拟响应验证同步终态；上表历史真实结果仅覆盖文生视频。Veo 高清、续写、对象、重拍和批量查询尚未由此包提供。

验证记录：`lfx extension validate --execute-imports` 通过；公开的 0.1.1 wheel 在新的 Langflow 1.12.5 环境中加载了 32 个命名服务组件与模型 Provider；18 个首跑 JSON 和 15 个独立查询 JSON 均可导入。GPT Image UI 首跑后，其余 14 个媒体服务也各新发一次组件调用，全部到终态、媒体可打开、各匹配唯一扣费。Midjourney、Grok 原同步提交超时后只读找回原任务，未重试生成。[脱敏读回](tests/evidence/)区分新付费调用、旧任务查询和账单。
