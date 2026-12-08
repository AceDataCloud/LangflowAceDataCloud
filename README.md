# Ace Data Cloud model provider for Langflow

Version 1.0 registers **Ace Data Cloud** in **Settings → Model Providers**. It loads zero media and search nodes. Install it in the Python environment that runs Langflow, restart the server, and check `lfx extension list`. [中文指南](README_zh_CN.md)

```sh
python -m pip install "lfx-acedatacloud>=1,<2"
```

Open [Ace Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen), select **General application**, and copy an application key or create one under **Manage Keys**. If the key has **Allowed APIs** restrictions, allow the model catalog and the chat models you use. Save the raw key in **Settings → Global Variables** as a **Credential** named `ACEDATACLOUD_API_KEY`. Open **Model Providers → Ace Data Cloud**, select your models, then use **Language Model → Ace Data Cloud**. The model list depends on your account. [Example chat flow](examples/chat_model.json) · [Model access and pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen)

## Upgrading saved flows

The old 0.1.11 aggregate registered 37 canvas components under `ace_data_cloud`. Version 1.0 keeps the model provider, its credential name and the Python distribution name. If you need those original canvas IDs today, pin `lfx-acedatacloud==0.1.11` in the existing environment while migrating in a separate one. [Previous release](https://pypi.org/project/lfx-acedatacloud/0.1.11/)

To upgrade **without converting existing flows**, install `python -m pip install "lfx-acedatacloud[legacy]>=1,<2"` and restart. The optional compatibility wheel retains the 37 old IDs and imports.

1. Export the flow JSON from Langflow. In a separate environment install this provider. List the native service packages that the exported flow actually uses.
2. Install the listed service packages in the migration environment and on the destination Langflow server. Convert the file to a **new** JSON file.
3. Import the new file into a test project, check fields and connections, and select the original Credential global variables in that environment. Test before replacing the operational flow. Custom component code and global values remain in your exported files; keep exports private.

```sh
lfx-acedatacloud-migrate flow.json --list
# Example for a flow using the Suno nodes:
python -m pip install lfx-acedatacloud-suno
lfx-acedatacloud-migrate flow.json --output flow.v1.json
```

The converter preserves user inputs, node positions, edges and credential references. Custom nodes with hand-written imports, dynamic imports or cross-service code may require manual edits. Keep the original export and use the legacy extra while validating them. Chat-only flows already use the same provider. Service packages can also be installed on their own; remote MCP Tools connections continue to use their existing endpoints. [Suno](https://pypi.org/project/lfx-acedatacloud-suno/) · [Google Search](https://pypi.org/project/lfx-acedatacloud-google-search/) · [Service guides](guides/)
