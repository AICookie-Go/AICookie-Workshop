# 电脑试玩环境

**首次先读 [START.md](../../../START.md)。** 在 WorkBuddy 打开路径简短、不含空格的英文空白目录并发送[公开仓库链接](https://github.com/AICookie-Go/AICookie-Workshop)。让助手把 `start.sh` 或 `start.ps1` 保存到该目录，按 START.md 核对脚本的 SHA-256，匹配后再执行首次准备命令。脚本优先使用同层预放的同名 ZIP，否则匿名取得 v0.2.0 完整活动包，校验后解压到 `AICookie-Workshop/`。

| 系统 | 首次准备 | 只复查本机 C11 |
| --- | --- | --- |
| Mac（Apple 芯片） | `bash start.sh setup` | `bash start.sh run tools/creator.py doctor` |
| Windows x64 PowerShell | `& .\start.ps1 setup` | `& .\start.ps1 run tools/creator.py doctor` |

启动脚本与 `.aicookie/` 工具环境在同一层，作品和用例在 `AICookie-Workshop/ideas/`。从活动根目录执行上表命令。S3 Lite 负责为掌机芯片编译程序，电脑试玩使用完整包内置的 Zig C 编译器。分别查看 S3 编译和本机 C11 编译、链接、运行结果。都通过就[回到作品](#回到刚才的作品)，正常续改无需重装。

已有独立解压的原工程时，可继续在原工程根目录使用 `bash tools/workshop.sh run tools/creator.py doctor` 或 `& .\tools\workshop.ps1 run tools/creator.py doctor`，不用覆盖原工程。

助手先确认正在操作创作者的电脑还是远端环境，记录系统、架构、终端、项目版本和当前改动。已有 Git 工程可运行 `git status --short --branch`，使用[活动 ZIP](../../offline.md)时直接检查解压目录。保留 `ideas/`、原工程、其他版本的工具和代理设置。远端检查结果只能说明远端状态。

**只检查时不安装。** 需要安装时，先说明缺项、来源、影响范围及所需权限，按现有授权执行。只在必要时请创作者确认系统弹窗或授权。核验发行方和对应版本的签名或校验值，拒绝不匹配的包。不要写永久 PATH、覆盖其他工具链或降低系统安全策略。

## 源码试玩

若 Zig 缺失或损坏，先保留作品，按[缓存说明](../../../sdk/lite/README.md#缓存与检查)核对缺项。同版完整包需要重新解压时，另开空白活动目录准备。常规系统编译器设置不会覆盖活动包的绑定。

下文的 `setup-host.sh` 和 `setup-host.ps1` 供单独使用系统工具时排查，活动包可以沿用上表的本地环境。两个主机脚本都能从没有 Python 的系统开始检查。找到 Python 3.9+ 后会调用 `tools/creator.py doctor`，用内置的最小 C11 程序验证编译、链接和运行。脚本不安装软件，不执行用户作品。检查通过后即可跳过下面的安装步骤。

### macOS

1. 活动环境运行上表的 Mac 命令。使用系统环境时运行 `bash tools/setup-host.sh`。用 `uname -m` 确认当前进程架构。Apple 芯片上若当前终端在转译环境中，优先复用已有且能运行的工具，避免混用两套 Homebrew。
2. **缺 C 编译器**时检查 `xcode-select -p` 和 `xcrun --find clang`。已有 Xcode 时先核对开发者目录。确实未装时，按 [Apple 命令行工具说明](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools)运行 `xcode-select --install`，由用户完成系统弹窗后复检。无需为了试玩安装完整 Xcode。
3. 使用活动包时优先复用包内环境。仅独立使用系统环境且**缺 Python** 时先复查装好命令行工具后的状态。有 Homebrew 可运行 `brew install python@3.12`。当前终端使用 `export PATH="$(brew --prefix python@3.12)/libexec/bin:$PATH"`，再核对 `python3 --version`。没有 Homebrew 时可取 [Python 官方 macOS 安装包](https://docs.python.org/3/using/mac.html)，按当前系统选受支持的 universal2 版本。无需替换系统 Python。
4. 重跑第 1 步同一条命令。若需要指定工具，在同一个终端临时设置 `export CC="$(xcrun --find clang)"`。仅在上一步已找到 Clang 时设置。

### Windows

在原生 PowerShell 中运行上表的 Windows 命令。单独检查系统环境时执行 `powershell -NoProfile -File .\tools\setup-host.ps1`。若组织策略阻止运行脚本，保留策略，改用系统允许的终端检查 `Get-Command py,python,gcc,clang -All -ErrorAction SilentlyContinue` 和 `py -0p`。Windows 应用商店占位入口不能证明 Python 已安装。WSL 的工具不自动供原生 Windows 使用。

活动包使用自己的 Python。仅单独准备系统环境且**缺 Python** 时，已有 Python Install Manager 可跳过第一行。已有解释器可直接使用，无需切换管理器。以下为 [Python 官方 Windows 安装方式](https://docs.python.org/3/using/windows.html)，示例选择 Python 3.12。安装后如当前进程找不到新命令，重新打开终端再继续。

```powershell
winget install 9NQ7512CXL7T -e
py install 3.12
py -3.12 -c "import sys; print(sys.executable, sys.version)"
```

无 WinGet 时可使用 Python 官网或 Microsoft Store 提供的 Python Install Manager。若旧版启动器接管了 `py`，先看 `py -0p`，已安装新管理器时可以用 `pymanager` 调用其管理命令。保留原有解释器。

**缺 C11 编译器** 时，优先沿用能通过本仓库探针的 GCC 或 Clang。Windows x64 可使用 [MSYS2 UCRT64](https://www.msys2.org/)。先查已有安装，缺失时从官方发行页选匹配架构的安装器，按[安装及校验说明](https://www.msys2.org/docs/installer/)用 `Get-FileHash -Algorithm SHA256` 对照同版摘要。以下以新安装到 `C:\msys64` 为例，已有安装按实际位置替换，跳过安装器步骤。

1. 将 `$installer` 设为已核验的 x64 安装器完整路径。仅在目标目录不存在并已授权安装时运行 `& $installer in --confirm-command --accept-messages --root C:/msys64`，等待完成。也可使用其图形向导。
2. 在 **MSYS2 UCRT64 终端** 运行 `pacman -S --needed mingw-w64-ucrt-x86_64-gcc`。若已有工具提示需要更新，先说明对原安装的影响，按 [MSYS2 升级指南](https://www.msys2.org/docs/updating/)处理。
3. 回到 **PowerShell**，仅对本次会话配置并验证，后续试玩沿用这个环境。下例仅供独立使用系统编译器时检查原工程。

```powershell
$env:Path = "C:\msys64\ucrt64\bin;$env:Path"
$env:CC = "C:\msys64\ucrt64\bin\gcc.exe"
powershell -NoProfile -File .\tools\setup-host.ps1
```

Windows 11 ARM64 参考 [MSYS2 ARM64 说明](https://www.msys2.org/docs/arm64/)，使用 CLANGARM64 环境的 `pacman -S --needed mingw-w64-clang-aarch64-clang`，将上例改为对应的 `clangarm64\bin` 和 `clang.exe`。这一路线需在实际机器上验证。Windows 各架构的完整新机体验尚待实测。

### 判断是否可用

- 已有 Python 时也可直接运行 `python3 tools/creator.py doctor`。确认 `local_requirements_found` 为真，`missing` 为空，`probe` 下的 `compile`、`link`、`run` 均为 `PASS`。失败时查首个失败阶段和 `detail`。如指定的 `CC` 无效，修正当前会话的路径，勿把编译选项写进 `CC`。
- 编译失败先查 C11 支持、头文件和系统开发工具。链接失败查同架构链接器、标准库和数学库。运行失败查临时目录权限、运行库和系统策略。若 `missing` 列出仓库文件，补齐同版源码，重装编译器无助于恢复缺失文件。
- 回到原请求，只对审查过的可信源码执行检查、[回放](../behavior-tests.md)或试玩。端口占用可给 `workbuddy.py` 加 `--port 0`，保留其他服务。看到浏览器实际加载并响应按键后才能报告交互通过。

### 本机页面显示 502

仅针对助手启动的 `127.0.0.1` 地址，先核对进程和实际端口。若 Python 回读走了系统代理，用 `curl --noproxy 127.0.0.1 "http://127.0.0.1:实际端口/"` 对照，Windows 使用 `curl.exe`。成功时检查浏览器的本机例外规则。保留系统和全局代理设置。本机回读通过只说明服务可访问，浏览器按键仍需单独验证。

## 回到刚才的作品

- **只想玩示例或已有作品**　在活动根目录运行 `bash start.sh run workbuddy.py examples/original/stopwatch.c` 或 `& .\start.ps1 run workbuddy.py examples/original/stopwatch.c`。玩自己的作品时换成 `ideas/作品名.c`，只运行可信源码。
- **已有作品要小改**　从[原任务](../../../AGENTS.md#本地作品)继续，保留已有修改，不重新创建项目。
- **确实在新建或大改**　回到[新作流程](../../../skills/m1-create/SKILL.md)的中断位置。不要再走一遍首次引导。
- **只检查环境**　报告每个阶段的结果后结束，不自动启动作品。
