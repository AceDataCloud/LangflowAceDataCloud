# Langflow 的 Ace Data Cloud 模型供应商

1.0 版在 **Settings → Model Providers** 注册 **Ace Data Cloud**，默认加载 0 个媒体或搜索节点。请在运行 Langflow 的 Python 环境里安装，重启后用 `lfx extension list` 检查。[English](README.md)

```sh
python -m pip install "lfx-acedatacloud>=1,<2"
```

登录 [Ace 应用控制台](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)，在通用应用复制 Key，或从「管理密钥 → 创建」新建。受限密钥需要允许模型目录及所用的聊天 API。在 Langflow 的 **Settings → Global Variables** 创建 **Credential**，名称填 `ACEDATACLOUD_API_KEY`。在 **Model Providers → Ace Data Cloud** 启用所需模型，即可在画布的 Language Model 中选择。可用模型随账号权限变化。[聊天示例](examples/chat_model.json) · [模型与价格](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)

## 从 0.1.11 迁移

如果要升级且继续运行旧流程，可以安装 `python -m pip install "lfx-acedatacloud[legacy]>=1,<2"` 并重启。可选兼容包保留 37 个旧节点和已有 Python 导入路径。

旧合集的 37 个节点使用 `ace_data_cloud` 标识。仍在运行这些流程的环境可固定安装 `lfx-acedatacloud==0.1.11`，在独立环境迁移。导出旧流程的 JSON，然后运行：

```sh
lfx-acedatacloud-migrate flow.json --list
# 按输出安装所需单品。以 Suno 为例：
python -m pip install lfx-acedatacloud-suno
lfx-acedatacloud-migrate flow.json --output flow.v1.json
```

将列出的单品也安装到目标 Langflow 环境，导入新文件，检查端口、参数、连线和全局凭据绑定后再切换。转换保留用户输入和原文件；全局凭据的值由目标环境管理。只使用模型的流程继续选择同名供应商，远程 MCP 工具可照常使用。[旧版](https://pypi.org/project/lfx-acedatacloud/0.1.11/) · [单品指南](guides/)

手工改过导入、动态导入或跨服务代码的自定义节点可能需要手动调整。请保留原始导出，并在兼容环境中验证。
