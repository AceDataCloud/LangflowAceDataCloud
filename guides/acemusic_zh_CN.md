# Langflow 中的 ACE Music

在 Langflow 的 Python 环境中安装 [v0.1.5 的 ACE Music wheel](https://github.com/AceDataCloud/LangflowAceDataCloud/releases/tag/v0.1.5)，也可以在该版本的源码目录运行 `python -m pip install ./packages/acemusic`。重启后搜索 **ACE Music**，可以找到生成歌曲、查询任务、管理素材三个节点。

在 Langflow 中创建私有凭据，填入有 `/acemusic/audios` 和 `/acemusic/tasks` 权限的[应用 API Key](https://platform.acedata.cloud/console/applications)，并绑定到两个节点。输入创意，选择 `acemusic-v1.1` 或 `acemusic-v1`，运行一次生成。把输出连接到查询节点，也可使用单独查询示例粘贴原任务号。部分失败的状态为 `partial_failed`，可使用已交付的单曲。[接口文档](https://github.com/AceDataCloud/ACEMusicAPI)

在 Assets 节点导入 MIDI 或视频、按 ID 读取已有素材，或分页查询历史。图片导入和引用图片生成歌曲暂时返回 HTTP 503，已有图片素材的详情和历史仍可查询。将素材 ID 和类型一起填入 v1.1 Generate 节点。导入和查询需要密钥拥有素材接口权限。
