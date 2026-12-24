# 活动离线创作包

**会前只需装好 WorkBuddy，确认能对话。** 组织者在现场提供按电脑系统打包的 AICookie-Workshop ZIP。参与者无需 GitHub 账号、Git 或仓库权限。包内有源码、示例、说明和 S3 Lite 资源，WorkBuddy 对话仍需联网。[精简环境](../sdk/lite/README.md)内含 Python、CMake、Ninja、Xtensa 工具和电脑试玩用的 Zig，无需在现场另找下载地址。

首次安装建议预留 3 GiB 空间。工具按当前用户、按版本保存在工程外。默认安装路径含中文、空格或过长时，请助手在当前终端将 `AICOOKIE_WORKSHOP_HOME` 设为工程外可写的英文短路径。Windows 示例为 `$env:AICOOKIE_WORKSHOP_HOME="D:\AIC"`，需按本机可用驱动器选择。后续沿用同一路径。

## 收到 ZIP 后

| 你的电脑 | 向组织者领取的活动包 |
| --- | --- |
| Mac（Apple 芯片） | `AICookie-Workshop-v0.2.0-macos-arm64.zip` |
| Windows x64 | `AICookie-Workshop-v0.2.0-windows-x64.zip` |

本版在 Apple 芯片 Mac 上已完成安装、S3 编译和电脑秒表试玩验证。Windows x64 只完成归档和文件检查，组织者请先在同系统的活动电脑上彩排。

如果拿到的是仓库源码 ZIP，里面缺少 S3 Lite 的大文件。请向组织者换取上表对应的活动包。

1. 确认版本与电脑系统匹配。组织者同时提供摘要时，在下载目录核对 ZIP。Mac 可用 `shasum -a 256 "文件名.zip"`，Windows PowerShell 用 `Get-FileHash "文件名.zip" -Algorithm SHA256`。摘要不一致时停止，向组织者重新取包。
2. 完整解压到**新目录**。Mac 在访达里双击解压。若用命令行，请用 `ditto -x -k 活动包.zip 新目录`。部分旧版 `unzip` 会在中文文件名处出错。Windows 在资源管理器选择“全部解压”。已有作品先[备份](development/project-handoff.md#备份作品)，不要覆盖旧目录。打开 WorkBuddy，选择同时包含 `AGENTS.md`、`workbuddy.py` 和 `tools/` 的文件夹。核对 `iterations/VERSION`。
3. 发送[首页指令](../README.md#复制给-ai)。让助手先安装或复用 S3 Lite 并编译最小程序，再看电脑的 C11 编译、链接和运行检查。两项通过再说创意。续改时直接打开保存作品的原文件夹，告诉助手要改什么。

### 现场手动检查

在刚才打开的文件夹运行。首次 `setup` 包含验证。已装好后可用 `doctor` 核对状态。最后一条仅用于确认电脑能否打开秒表。逐条查看结果，已经验证的步骤可以跳过。

**Mac（Apple 芯片）**

```bash
bash tools/workshop.sh setup
bash tools/workshop.sh doctor
bash tools/workshop.sh run workbuddy.py examples/original/stopwatch.c
```

**Windows x64（PowerShell）**

```powershell
& .\tools\workshop.ps1 setup
& .\tools\workshop.ps1 doctor
& .\tools\workshop.ps1 run workbuddy.py examples/original/stopwatch.c
```

按 A 开始，按 A 暂停，按 B 清零。要看到浏览器确实响应按键，才能确认试玩成功。S3 探针只检验编译环境。正式 [M1 SDK](../sdk/m1/README.md) 和固件预览工具另行提供，现场不刷机。

| 遇到的情况 | 怎样继续 |
| --- | --- |
| 文件不全、系统不匹配、校验失败 | 保留原作、包版本、报错和缺少的文件名。由组织者核对同版资源，取回完整可信包。不要跳过校验 |
| S3 编译通过，电脑试玩检查失败 | 按[电脑试玩环境](development/engineering/host-setup.md)只修复本机编译器或运行问题，无需重装 S3 工具 |
| 工具已经就绪，暂时无法使用 WorkBuddy | 可信示例可在本机手动运行。恢复连接后在同一工程继续 |
| 换电脑后看不到作品 | 活动包不含旧电脑的 `ideas/`。从个人备份[恢复作品](development/project-handoff.md#换电脑后恢复) |

## 组织者怎么取包

组织者需要 [AICookie-Go/AICookie-Workshop 私有仓库](https://github.com/AICookie-Go/AICookie-Workshop)的读取权限。登录 GitHub，打开[私有 Releases](https://github.com/AICookie-Go/AICookie-Workshop/releases)，在 `v0.2.0` 的 **Assets** 中按上表文件名下载所需平台的活动包和相应校验资料。若文件尚未发布或不完整，请联系维护者核实。

**不要分发 GitHub 自动生成的 Source code（zip）、Code → Download ZIP 或 Actions 源码归档。** 源码仓库不含 S3 Lite 大文件。组织者向参与者直接提供已验证的活动包，勿转交账号、令牌或私有下载链接。

分发前在新目录解压，核实 `tools/` 入口和对应系统的 S3 Lite 资源实际存在。分别在 Apple 芯片 Mac 和 Windows x64 按上面的步骤验证，记录实际系统、版本、摘要、联网情况、两项检查和按键结果。对缺少的工具、未验证的平台和需联网的部分提前说明。对最终分发的 ZIP 计算摘要，勿打包个人作品、凭据和临时生成物。
