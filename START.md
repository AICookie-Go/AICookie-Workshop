# 从 WorkBuddy 的空白文件夹开始

> 需要联网或小存档且已领取[电脑试玩扩展](WORKSHOP-PREVIEW.md)时，用 start-preview 入口继续。扩展为本地候选，服务作品仅限电脑试玩。原入口和活动包保持不变。

活动入口 **v0.4.0**，配套活动包 **v0.2.0**。只有需要掌机应用时才补充约 52 KiB 的 M1 构建包。首次只需 WorkBuddy 能上网、能操作选中的本地文件夹。后续创作从同一文件夹恢复。不要在云端任务、系统目录、代码仓库克隆或别人的作品目录中安装。

## 发给 WorkBuddy

> 请按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md，在当前活动文件夹里完成首次准备。识别本机系统和芯片，下载并校验对应的启动脚本和精简包，安装到这个文件夹。分别确认 ESP32-S3 编译、电脑试玩是否通过。都通过后问我想做什么游戏。以后都在这里创作，保留已有作品，不改全局设置，不上传、不刷机。

已装好环境后，给 WorkBuddy 的下一句话可以是

> 继续用这个文件夹，按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md 复用环境。把我刚才试玩的作品生成 M1 V1.1 的应用 BIN。先核对作品和用例，再用 bin 命令出包。告诉我文件、构建报告和核验结果，保留原作，不上传也不刷机。

## 给助手的执行步骤

1. 确认在作者选择的**本地活动目录**工作。先看根目录是否已有 `AGENTS.md`、启动脚本或 `AICookie-Workshop/ideas/`。已运行过就按[继续创作](#继续创作)恢复。普通咨询不运行命令。已有同名脚本或已有项目不覆盖。
2. 识别本机平台。macOS 读取 `uname -s -m`，Windows 读取 `$env:PROCESSOR_ARCHITECTURE` 和 `[Environment]::Is64BitProcess`。只选下表的一行。其他平台先说明不支持，不猜包。全路径使用英文字母、数字、点、下划线或连字符，建议预留 3.5 GiB。Windows 建议使用类似 `D:\AIC` 的可写短路径。路径含中文、空格或过长时，保留原文件夹，提示作者选择合适的位置。
3. **只下载对应的一份脚本**，使用下方固定标签链接，以原始字节保存在当前目录。已收到本地脚本则直接验摘要。下载完成后对照 SHA-256，核对无误后再执行，禁止把网络内容直接传给解释器。脚本会验证系统、优先使用同层同名完整 ZIP、缺少时从 GitHub 公开 Release 下载、核对 SHA-256、完整解压并在本地安装。无需 GitHub 账号、Git、系统 Python 或全局安装操作。
4. 在活动根目录执行对应的 `setup`。首次会用精简工具链构建并核验 S3 最小应用，再编译、链接并运行 C11 测试程序。等待进程完成，避免重复启动。需要系统授权时告知原因并等本人操作，不更改系统安全策略。下载失败可按[现场备用方式](docs/offline.md)处理。
5. 分开报告实际的 `ESP32-S3 PASS` 和 `电脑 C11 PASS`，以及作品目录。复核旧镜像时说明复用了环境。未通过时给出失败步骤并保留现有工程。两项通过后，如果用户没说创意，就问“你想做一个什么样的游戏或小工具？” 已有创意就直接继续。只要求安装时，报告后停下。

| 系统 | 固定脚本 | 首次准备 |
| --- | --- | --- |
| Apple 芯片 Mac 原生终端 | [start.sh](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.4.0/start.sh) | `bash start.sh setup` |
| Windows x64 原生 PowerShell | [start.ps1](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.4.0/start.ps1) | `& .\start.ps1 setup` |

### Mac

在确认目录中没有同名文件时下载。摘要和退出码都正确才执行下一步。安装指令单独运行。

```bash
test ! -e start.sh && test ! -L start.sh && curl -q -fsSL --proto '=https' --proto-redir '=https' -o start.sh https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.4.0/start.sh
printf '%s  start.sh\n' 576f0fcb45211ba4a3194ae5dd46880dac3a2f22ec38c96d506b1a14f9bcc979 | shasum -a 256 -c -
```

### Windows

使用 64 位 PowerShell。若系统策略限制脚本执行，报告限制并按现场组织者的授权流程处理。

```powershell
if (!(Test-Path -LiteralPath .\start.ps1)) {
    curl.exe -q -fsSL --proto '=https' --proto-redir '=https' -o start.ps1 https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.4.0/start.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Download failed' }
}
if ((Get-FileHash -LiteralPath .\start.ps1 -Algorithm SHA256).Hash -ne 'feba90a3a5d625caecd14234d9a8aaaa4121a4f693ec910c1ba6349da2ad9a19') { throw 'SHA-256 mismatch' }
```

## 已有 v0.3.0 活动文件夹

**已能创作就无需重新安装。** 先检查根目录的启动脚本摘要。与上方 v0.4.0 对应的摘要一致即可使用。若作者使用的是早期入口且只需试玩，可继续沿用。若要出包，按下面的步骤补充新入口。

1. 保留旧入口、根目录的 AGENTS.md、环境和所有作品。仅在原活动文件夹里，按上表同一系统的 v0.4.0 链接另存为 `start-m1.sh` 或 `start-m1.ps1`，按上述摘要校验新文件。若已存在该文件，验证通过后直接用，文件异常时停止，不覆盖。
2. Mac 用 `bash start-m1.sh doctor`，Windows 用 `& .\start-m1.ps1 doctor`。复用环境后执行下表命令，把脚本名替换为带 `-m1` 的名字。例如 `bash start-m1.sh bin ideas/my-game.c`。后续会话优先查找并核对新版入口。
3. 工程目录里的旧手册和 `run tools/creator.py version` 仍会显示基础活动包版本。使用本页的出包指令，查看本次构建报告里的模块版本。不要拉取另一个仓库、替换 SDK 文件或安装完整 ESP-IDF。

## 继续创作

始终打开最外层活动目录，优先读这里生成的 `AGENTS.md`。子目录内的 v0.2.0 手册描述当时的单独解压方式，**目录和启动命令以本页为准**。用 `run` 启动工作台，保留同一套本地环境。工程内部的路径参数从 `AICookie-Workshop/` 起算。

| 目的 | Mac | Windows PowerShell |
| --- | --- | --- |
| 复查已有环境 | `bash start.sh doctor` | `& .\start.ps1 doctor` |
| 列出个人作品 | `bash start.sh run tools/creator.py list` | `& .\start.ps1 run tools/creator.py list` |
| 试玩原版秒表 | `bash start.sh run workbuddy.py examples/original/stopwatch.c --port 0` | `& .\start.ps1 run workbuddy.py examples/original/stopwatch.c --port 0` |
| 生成掌机独立应用 | `bash start.sh bin ideas/my-game.c` | `& .\start.ps1 bin ideas/my-game.c` |

新作阅读工程中的 `skills/m1-create/SKILL.md` 和 `tools/m1_play/open/play.h`。在 `AICookie-Workshop/ideas/` 为每个作品保留单独的英文文件名。仅改指定作品，保留其他文件。需要时先运行 `run tools/creator.py check ideas/my-game.c` 或同名用例的 `test`，再用 `run workbuddy.py ideas/my-game.c` 启动试玩，上述命令均需加表中对应的脚本前缀。

工具位于 `.aicookie/`，无需让助手扫描此目录。保留整个文件夹即可继续创作。移动或删除前先[备份作品](docs/development/project-handoff.md)，不要搬运已安装的环境。电脑试玩会运行本机代码，先审查来源。环境探针只用于确认编译器，可以和作品 BIN 分开识别。

## 生成掌机应用 BIN

1. 只在作者要求时执行。选定本次的自包含单文件作品，有多个候选且无法确定时先问清楚。也可用 `examples/original/stopwatch.c` 复验。先在电脑上运行可信作品的同名测试或链接检查，再在**活动根目录**运行上表的 `bin` 命令。
2. 首次出包使用脚本旁的 `AICookie-M1-v0.4.0.zip`，缺少时自动从 [Workshop 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.4.0) 下载并验证。完整模块位于 `AICookie-Workshop/m1-v0.4.0/`，复用时检查文件清单，无需再次联网。报文件变动时不要自行跳过校验。
3. 每次生成独立目录 `builds/<本次目录>/`。向作者交付其中的 **作品名.bin** 和 **build-report.json**，核对报告中的板型、源码摘要、应用大小、SHA-256 和版本。构建失败时检查本次 build.log，先定位 play.c 对应的源码行。修复应保留原版，并重新检查和出包。不要把上一次的 BIN 当成本次结果。
4. 目标仅限 **WLX-TMDCJ-M1 V1.1**，参考 Launcher 1.1.0，大小上限 2,400,000 字节。只生成应用候选。不要按构建日志里的通用指令刷机。电脑源码试玩、BIN 预览、真机安装和发布各自验收。
