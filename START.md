# 从 WorkBuddy 的空白文件夹开始

活动入口 **v0.3.0**，配套活动包 **v0.2.0**。首次只需 WorkBuddy 能上网、能操作选中的本地文件夹。后续创作从同一文件夹恢复。不要在云端任务、系统目录、代码仓库克隆或别人的作品目录中安装。

## 发给 WorkBuddy

> 请按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md，在当前活动文件夹里完成首次准备。识别本机系统和芯片，下载并校验对应的启动脚本和精简包，安装到这个文件夹。分别确认 ESP32-S3 编译、电脑试玩是否通过。都通过后问我想做什么游戏。以后都在这里创作，保留已有作品，不改全局设置，不上传、不刷机。

## 给助手的执行步骤

1. 确认在作者选择的**本地活动目录**工作。先看根目录是否已有 `AGENTS.md`、启动脚本或 `AICookie-Workshop/ideas/`。已运行过就按[继续创作](#继续创作)恢复。普通咨询不运行命令。已有同名脚本或已有项目不覆盖。
2. 识别本机平台。macOS 读取 `uname -s -m`，Windows 读取 `$env:PROCESSOR_ARCHITECTURE` 和 `[Environment]::Is64BitProcess`。只选下表的一行。其他平台先说明不支持，不猜包。全路径使用英文字母、数字、点、下划线或连字符，建议预留 3.5 GiB。Windows 建议使用类似 `D:\AIC` 的可写短路径。路径含中文、空格或过长时，保留原文件夹，提示作者选择合适的位置。
3. **只下载对应的一份脚本**，使用下方固定标签链接，以原始字节保存在当前目录。已收到本地脚本则直接验摘要。下载完成后对照 SHA-256，核对无误后再执行，禁止把网络内容直接传给解释器。脚本会验证系统、优先使用同层同名完整 ZIP、缺少时从 GitHub 公开 Release 下载、核对 SHA-256、完整解压并在本地安装。无需 GitHub 账号、Git、系统 Python 或全局安装操作。
4. 在活动根目录执行对应的 `setup`。首次会用精简工具链构建并核验 S3 最小应用，再编译、链接并运行 C11 测试程序。等待进程完成，避免重复启动。需要系统授权时告知原因并等本人操作，不更改系统安全策略。下载失败可按[现场备用方式](docs/offline.md)处理。
5. 分开报告实际的 `ESP32-S3 PASS` 和 `电脑 C11 PASS`，以及作品目录。复核旧镜像时说明复用了环境。未通过时给出失败步骤并保留现有工程。两项通过后，如果用户没说创意，就问“你想做一个什么样的游戏或小工具？” 已有创意就直接继续。只要求安装时，报告后停下。

| 系统 | 固定脚本 | 首次准备 |
| --- | --- | --- |
| Apple 芯片 Mac 原生终端 | [start.sh](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.3.0/start.sh) | `bash start.sh setup` |
| Windows x64 原生 PowerShell | [start.ps1](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.3.0/start.ps1) | `& .\start.ps1 setup` |

### Mac

在确认目录中没有同名文件时下载。摘要和退出码都正确才执行下一步。安装指令单独运行。

```bash
test ! -e start.sh && test ! -L start.sh && curl -q -fsSL --proto '=https' --proto-redir '=https' -o start.sh https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.3.0/start.sh
printf '%s  start.sh\n' 49e254aaca164c73839169aac5ccdb5d81b0dba4847b87f9c04e26160e87c739 | shasum -a 256 -c -
```

### Windows

使用 64 位 PowerShell。若系统策略限制脚本执行，报告限制并按现场组织者的授权流程处理。

```powershell
if (!(Test-Path -LiteralPath .\start.ps1)) {
    curl.exe -q -fsSL --proto '=https' --proto-redir '=https' -o start.ps1 https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.3.0/start.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Download failed' }
}
if ((Get-FileHash -LiteralPath .\start.ps1 -Algorithm SHA256).Hash -ne '065934fd6e69a949f9ca53dc9889d3f52fd895316b903c6a08568727a79bec85') { throw 'SHA-256 mismatch' }
```

## 继续创作

始终打开最外层活动目录，优先读这里生成的 `AGENTS.md`。子目录内的 v0.2.0 手册描述当时的单独解压方式，**目录和启动命令以本页为准**。用 `run` 启动工作台，保留同一套本地环境。工程内部的路径参数从 `AICookie-Workshop/` 起算。

| 目的 | Mac | Windows PowerShell |
| --- | --- | --- |
| 复查已有环境 | `bash start.sh doctor` | `& .\start.ps1 doctor` |
| 列出个人作品 | `bash start.sh run tools/creator.py list` | `& .\start.ps1 run tools/creator.py list` |
| 试玩原版秒表 | `bash start.sh run workbuddy.py examples/original/stopwatch.c` | `& .\start.ps1 run workbuddy.py examples/original/stopwatch.c` |

新作阅读工程中的 `skills/m1-create/SKILL.md` 和 `tools/m1_play/open/play.h`。在 `AICookie-Workshop/ideas/` 为每个作品保留单独的英文文件名。仅改指定作品，保留其他文件。需要时先运行 `run tools/creator.py check ideas/my-game.c` 或同名用例的 `test`，再用 `run workbuddy.py ideas/my-game.c` 启动试玩，上述命令均需加表中对应的脚本前缀。

工具位于 `.aicookie/`，无需让助手扫描此目录。保留整个文件夹即可继续创作。移动或删除前先[备份作品](docs/development/project-handoff.md)，不要搬运已安装的环境。电脑试玩会运行本机代码，先审查来源。本版未包括正式 M1 板级 SDK，环境探针不用于上机。
