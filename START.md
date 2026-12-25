# 从 WorkBuddy 的空白文件夹开始

> v0.5.0 的 `setup` 自动获取并校验[电脑试玩扩展](WORKSHOP-PREVIEW.md)。首次准备或升级时运行一次。之后复用原活动目录，打开每次试玩实际打印的网址。联网与小存档仅限电脑端。

活动入口 **v0.5.0**，配套活动包 **v0.2.0**。只有需要掌机应用时才补充约 52 KiB 的 M1 构建包。首次只需 WorkBuddy 能上网、能操作选中的本地文件夹。后续创作从同一文件夹恢复。不要在云端任务、系统目录、代码仓库克隆或别人的作品目录中安装。

## 发给 WorkBuddy

> 请按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md，在当前活动文件夹里完成首次准备。识别本机系统和芯片，下载并校验对应的启动脚本和精简包，安装到这个文件夹。分别确认 ESP32-S3 编译、电脑 C11 和试玩扩展 0.5.0 是否通过。都通过后问我想做什么游戏。以后都在这里创作，保留已有作品，不改全局设置，不上传、不刷机。

已装好环境后，给 WorkBuddy 的下一句话可以是

> 继续用这个文件夹，按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md 复用环境。把我刚才试玩的作品生成 M1 V1.1 的应用 BIN。先核对作品和用例，再用 bin 命令出包。告诉我文件、构建报告和核验结果，保留原作，不上传也不刷机。

## 给助手的执行步骤

1. 确认在作者选择的**本地活动目录**工作。先看根目录是否已有 `AGENTS.md`、启动脚本或 `AICookie-Workshop/ideas/`。先比对下表脚本摘要，旧入口按[升级步骤](#已有-v030-活动文件夹)处理，已是本版按[继续创作](#继续创作)恢复。普通咨询不运行命令。已有同名脚本或已有项目不覆盖。
2. 识别本机平台。macOS 读取 `uname -s -m`，Windows 读取 `$env:PROCESSOR_ARCHITECTURE` 和 `[Environment]::Is64BitProcess`。只选下表的一行。其他平台先说明不支持，不猜包。全路径使用英文字母、数字、点、下划线或连字符，建议预留 3.5 GiB。Windows 建议使用类似 `D:\AIC` 的可写短路径。路径含中文、空格或过长时，保留原文件夹，提示作者选择合适的位置。
3. **只下载对应的一份脚本**，使用下方固定标签链接，以原始字节保存在当前目录。已收到本地脚本则直接验摘要。下载完成后对照 SHA-256，核对无误后再执行，禁止把网络内容直接传给解释器。脚本会验证系统、优先使用同层同名完整 ZIP、缺少时从 GitHub 公开 Release 下载、核对 SHA-256、完整解压并在本地安装。无需 GitHub 账号、Git、系统 Python 或全局安装操作。
4. 在活动根目录执行对应的 `setup`。首次会用精简工具链构建并核验 S3 最小应用，再编译、链接并运行 C11 测试程序。等待进程完成，避免重复启动。需要系统授权时告知原因并等本人操作，不更改系统安全策略。活动现场推荐把 U 盘提供的同层 ZIP（基础包、`AICookie-Preview-v0.5.0-release.zip`、`AICookie-M1-v0.4.0.zip`）与启动脚本放进同一目录以跳过下载；详情见[现场备用方式](docs/offline.md)。
5. 分开报告实际的 `ESP32-S3 PASS`、`电脑 C11 PASS` 和 `Workshop Preview v0.5.0 PASS`，以及作品目录。复核旧镜像时说明复用了环境。未通过时给出失败步骤并保留现有工程。三项通过且命令成功退出后，如果用户没说创意，就问“你想做一个什么样的游戏或小工具？” 已有创意就直接继续。只要求安装时，报告后停下。

| 系统 | 固定脚本 | 首次准备 |
| --- | --- | --- |
| Apple 芯片 Mac 原生终端 | [start.sh](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.5.0/start.sh) | `bash start.sh setup` |
| Windows x64 原生 PowerShell | [start.ps1](https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.5.0/start.ps1) | `& .\start.ps1 setup` |

### Mac

在确认目录中没有同名文件时下载。摘要和退出码都正确才执行下一步。安装指令单独运行。

```bash
test ! -e start.sh && test ! -L start.sh && curl -q -fsSL --proto '=https' --proto-redir '=https' -o start.sh https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.5.0/start.sh
printf '%s  start.sh\n' bb4f25aa1c0cb8c429acc224f05880137f3aceff093087b2c80e9309e9ea2b2a | shasum -a 256 -c -
```

### Windows

使用 64 位 PowerShell。先下载并核验下方脚本。默认策略为 Restricted 且设备允许在当前进程运行本地脚本时，使用 `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\start.ps1 setup`。后续命令也可用同一前缀替换 `& .\start.ps1`。不改用户或系统策略。若组织策略或签名要求仍阻止运行，保留错误并联系管理员。脚本会在活动目录内为 IDF 补齐并核验 `python\Scripts\python.exe` 和配套 DLL。

```powershell
if (!(Test-Path -LiteralPath .\start.ps1)) {
    curl.exe -q -fsSL --proto '=https' --proto-redir '=https' -o start.ps1 https://raw.githubusercontent.com/AICookie-Go/AICookie-Workshop/v0.5.0/start.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Download failed' }
}
if ((Get-FileHash -LiteralPath .\start.ps1 -Algorithm SHA256).Hash -ne '81e6b1a5dcdd09860c504e679a700e8c9e07b84eb5496f0fa35e714123954552') { throw 'SHA-256 mismatch' }
```

## 已有 v0.3.0 活动文件夹

v0.4.0、早期 v0.5.0 候选目录也按此流程升级。**原有工程、环境、存档和旧启动脚本全部保留。**

1. 按上表固定链接另存为 `start-050.sh` 或 `start-050.ps1`。校验时用实际文件名和上表相同的摘要。文件已存在先核对，异常时停下，不覆盖。旧的 `start-preview` 或 `start-m1` 不会自行升级。
2. 在活动根目录执行 `bash start-050.sh setup` 或 `& .\start-050.ps1 setup`。入口复用已校验的 v0.2.0 环境。若曾在 Windows 上因缺少 Python 入口失败，直接用同一目录重试。
3. 后续优先使用校验通过的 `start-050`，包括下表命令。执行 `run tools/creator.py capabilities`，核对 `preview_version` 与 `toolkit_version` 均为 `0.5.0`。内部环境自检仍会显示 v0.2.0，普通 BIN 使用 M1 v0.4.0。
4. 保留活动根目录的 `AICookie-Preview-v0.5.0-release.zip`，以后离线复核。缺包重跑 `setup`，下载失败按[现场备用方式](docs/offline.md)补齐。不要逐文件抓取源码或自行拼包。

## 继续创作

始终打开最外层活动目录，优先读这里生成的 `AGENTS.md`。子目录内的 v0.2.0 手册描述当时的单独解压方式，**目录和启动命令以本页为准**。用 `run` 启动工作台，保留同一套本地环境。工程内部的路径参数从 `AICookie-Workshop/` 起算。

| 目的 | Mac | Windows PowerShell |
| --- | --- | --- |
| 查看当前能力 | `bash start.sh run tools/creator.py capabilities` | `& .\start.ps1 run tools/creator.py capabilities` |
| 复查已有环境 | `bash start.sh doctor` | `& .\start.ps1 doctor` |
| 列出个人作品 | `bash start.sh run tools/creator.py list` | `& .\start.ps1 run tools/creator.py list` |
| 试玩原版秒表 | `bash start.sh run workbuddy.py examples/original/stopwatch.c` | `& .\start.ps1 run workbuddy.py examples/original/stopwatch.c` |
| 生成掌机独立应用 | `bash start.sh bin ideas/my-game.c` | `& .\start.ps1 bin ideas/my-game.c` |

默认端口 56997 被占用时会自动换端口。每次使用本次实际输出的网址，核对作品标题。显式指定被占用的端口会报错，可用 `--port 0` 自动分配。不要关闭其他作品。

新作阅读工程中的 `skills/m1-create/SKILL.md` 和 `tools/m1_play/open/play.h`。在 `AICookie-Workshop/ideas/` 为每个作品保留单独的英文文件名。仅改指定作品，保留其他文件。需要时先运行 `run tools/creator.py check ideas/my-game.c` 或同名用例的 `test`，再用 `run workbuddy.py ideas/my-game.c` 启动试玩，上述命令均需加表中对应的脚本前缀。

工具位于 `.aicookie/`，无需让助手扫描此目录。保留整个文件夹即可继续创作。移动或删除前先[备份作品](docs/development/project-handoff.md)，不要搬运已安装的环境。电脑试玩会运行本机代码，先审查来源。环境探针只用于确认编译器，可以和作品 BIN 分开识别。

## 生成掌机应用 BIN

1. 只在作者要求时执行。选定本次的自包含单文件作品，有多个候选且无法确定时先问清楚。也可用 `examples/original/stopwatch.c` 复验。先在电脑上运行可信作品的同名测试或链接检查，再在**活动根目录**运行上表的 `bin` 命令。
2. 首次出包使用脚本旁的 `AICookie-M1-v0.4.0.zip`，缺少时自动从 [Workshop 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.4.0) 下载并验证。完整模块位于 `AICookie-Workshop/m1-v0.4.0/`，复用时检查文件清单，无需再次联网。报文件变动时不要自行跳过校验。
3. 每次生成独立目录 `builds/<本次目录>/`。向作者交付其中的 **作品名.bin** 和 **build-report.json**，核对报告中的板型、源码摘要、应用大小、SHA-256 和版本。构建失败时检查本次 build.log，先定位 play.c 对应的源码行。修复应保留原版，并重新检查和出包。不要把上一次的 BIN 当成本次结果。
4. 目标仅限 **WLX-TMDCJ-M1 V1.1**，参考 Launcher 1.1.0，大小上限 2,400,000 字节。只生成应用候选。不要按构建日志里的通用指令刷机。电脑源码试玩、BIN 预览、真机安装和发布各自验收。
