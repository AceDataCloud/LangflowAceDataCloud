# Langflow 中的 ACE Music

在 Langflow 的 Python 环境中，从 [最新 GitHub Release](https://github.com/AceDataCloud/LangflowAceDataCloud/releases/latest) 安装 ACE Music wheel，或从 [PyPI](https://pypi.org/project/lfx-acedatacloud-acemusic/) 安装已发布版本。也可以在源码目录运行 `python -m pip install ./packages/acemusic`。

重启后搜索 **ACE Music**，可以找到生成歌曲、查询任务、管理素材三个节点。

## 绑定应用 API Key

1. 打开 [Applications 控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)。应用页还没有通用应用时，先点击 **初始化通用应用（Initialize General Application）**。
2. 复制应用 API Key，或通过 **Manage Keys** 创建。如果启用了 **Allowed APIs**，允许 `/acemusic/audios` 和 `/acemusic/tasks`。使用 Assets 节点时再允许 `/acemusic/assets`。
3. 在 Langflow 中打开 **Settings → Global Variables → Add New**，创建名为 `ACEDATACLOUD_API_KEY` 的 **Credential**，保存后绑定到对应节点。

## 生成并查询原任务

输入创意，选择 `acemusic-v1.1` 或 `acemusic-v1`，运行一次生成。把输出连接到查询节点，也可使用单独查询示例粘贴原任务号。部分失败的状态为 `partial_failed`，可使用已交付的单曲。[接口文档](https://github.com/AceDataCloud/ACEMusicAPI)

在 Assets 节点导入 MIDI 或视频、按 ID 读取已有素材，或分页查询历史。图片导入和引用图片生成歌曲暂时返回 HTTP 503，已有图片素材的详情和历史仍可查询。将素材 ID 和类型一起填入 v1.1 Generate 节点。导入和查询需要密钥拥有素材接口权限。
