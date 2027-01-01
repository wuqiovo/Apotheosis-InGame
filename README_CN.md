# Apotheosis InGame

[English](README.md) · [下载安装包](https://github.com/wuqiovo/Apotheosis-InGame/releases)

在《杀戮尖塔》一代中查看 [Apotheosis](https://github.com/StS-Apotheosis/Apotheosis) 的建议和胜率估计，随时按 **P** 交给 AI 操作或切回手动。本项目是非官方适配。沿用游戏原有画面设置和**真实存档**，托管会影响游戏进度，建议先备份。

## 安装

1. 在 Steam 订阅 [ModTheSpire](https://steamcommunity.com/sharedfiles/filedetails/?id=1605060445) 和 [BaseMod](https://steamcommunity.com/sharedfiles/filedetails/?id=1605833019)，等下载完成。关闭游戏和启动器。
2. 在 Releases 下载对应系统的 ZIP。推荐 **Full**，装好前置后可离线安装。**Lite** 首次安装用 curl 下载模型、引擎、NumPy 和 CommunicationMod。两版均自带独立 Python，无需编译。请勿下载 Source code 作为安装包。
3. 找到游戏的 `desktop-1.0.jar`，将 ZIP 解压到它旁边的 `mods` 文件夹（没有就新建）。Mac 可在 `SlayTheSpire.app/Contents/Resources` 中查找。打开 `mods/Apotheosis-InGame/`：

| 平台 | 操作 |
|---|---|
| Windows 10/11 x64 | 双击 `install.bat` |
| Linux x86-64，glibc 2.28+ | 在此目录执行 `sh install.sh` |
| macOS 11+，Apple Silicon | 在原生终端执行 `sh install.command` |

4. 从 Steam 启动带 Mod 的游戏，勾选 **BaseMod、CommunicationMod、Apotheosis InGame**。自己开局或继续存档。**P** 切换托管（默认关闭），**T** 切换提示，**H** 切换控制面板。安装后推理无需联网。

仅支持铁甲战士、静默猎手的标准模式。每日挑战、自定义、无尽模式不支持。联机和改动规则的 Mod 可能导致不同步。Windows、macOS 的游戏内兼容性仍待验证。部分上游界面为英文。

## 更新与排错

- 安装器遇到旧版 `ApotheosisNative.jar` 或 `SelfStsBridge.jar` 会停止。先将旧桥接 Mod 移到 `mods` 外备份，只保留一份 CommunicationMod 1.2.1。启用本 Mod 时会接管 CommunicationMod 的子进程，请不要同时运行其他 AI。
- 更新时关闭游戏，移走原解压文件夹 `Apotheosis-InGame/`，解压新版并再次安装。下载或模型检查失败会保留旧安装。校验失败请重新解压；Windows 路径过长可换较短的 Steam 库路径。
- 若卡住，按 P 恢复手动，必要时禁用本 Mod 重启。`mods/Apotheosis-InGame.logs/` 可能包含对局和本机路径，分享前请脱敏。
- 运行对应的 `uninstall` 脚本移除本 Mod 的 JAR 和 `.data` 目录。解压文件夹、日志和共享的 CommunicationMod 会保留，不需要时可手动删除。安装、更新、卸载均不改存档。

[构建步骤](README.md#build) · [第三方许可](THIRD_PARTY_NOTICES.md)
