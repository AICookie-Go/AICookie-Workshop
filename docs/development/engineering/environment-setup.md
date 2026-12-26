# M1 固件环境准备

## 现场先验证 S3 Lite

**先读仓库根目录 [START.md](../../../START.md)。** 会前只需装 WorkBuddy。现场打开一个空白活动文件夹，完整路径用简短英文，不含空格和特殊字符。发给助手[公开仓库链接](https://github.com/AICookie-Go/AICookie-Workshop)，让它将对应系统的 `start.sh` 或 `start.ps1` 单独保存到活动目录，按 START.md 核对脚本 SHA-256 后在这一层运行。

| 本机系统 | 首次安装或复用 | 已装好时检查 |
| --- | --- | --- |
| Apple 芯片 Mac | `bash start.sh setup` | `bash start.sh doctor` |
| Windows x64 PowerShell | `& .\start.ps1 setup` | `& .\start.ps1 doctor` |

`setup` 先找启动脚本旁边[对应平台的完整 ZIP](../../offline.md)。若未预放同名文件，脚本会匿名下载 [v0.2.0 活动包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0)。SHA-256 通过后，解压到 `AICookie-Workshop/`，工具环境放在同一层的 `.aicookie/`。不必手动解压或安装完整 ESP-IDF。

分别核对最小 ESP32-S3 程序编译、本机 C11 检查和试玩扩展 v0.5.0 校验。三项通过后再问创意。个人作品保存在 `AICookie-Workshop/ideas/`。续改在原活动目录使用 `bash start.sh run tools/creator.py list` 或 `& .\start.ps1 run tools/creator.py list` 查看已有作品，不重复安装。仅本机 C 编译器未通过时见[电脑试玩环境](host-setup.md)。

若已有独立解压的 v0.2.0 原工程，可在原工程根目录沿用 `bash tools/workshop.sh setup` 或 `& .\tools\workshop.ps1 setup`，检查时把 `setup` 换成 `doctor`。不向旧工程写入新启动脚本。

缺件或校验失败时保留原作和已有环境，核对同版本、同平台的完整包。不要跳过校验或改用其他板型。验证用的小程序不能安装到 M1。准备生成 M1 V1.1 应用时，v0.6.0 入口会按需取用[板级 SDK](../../../sdk/m1/README.md)。

## 旧版工程如何升级

- **已有 v0.3.0 至 v0.5.0 入口**　保留原活动目录、`AICookie-Workshop/ideas/`、已有的 v0.2.0 活动包和 `.aicookie/`，按 [START.md](../../../START.md#已有-v030-活动文件夹) 另存并校验新版入口，保留旧脚本。Mac 先运行 `bash start-060.sh setup`，Windows 先运行 `& .\start-060.ps1 setup`。下文及构建页命令均改用对应的带 `-060` 的脚本名。无需另装一套环境。
- **只有单独解压的 v0.2.0 工程**　保留原工程，在旁边新建空白活动目录，按 [START.md](../../../START.md) 完成准备。把备份的作品、相关资源和测试复制到新工程对应位置，遇到同名文件先比对，保留两个版本。不要复制整套旧工具或覆盖新工程。
- **维护者使用旧版完整源码**　另存原工程和未提交的修改，在新版完整源码中迁移作品并复查 `sdk/m1/kit.json` 与工具版本。不要混用 V1.0 驱动与 V1.1 套件。

## 需要正式 M1 应用时

**适用时机**　第一次准备 M1 出包、换机或构建工具报错。工具已就绪可直接到[构建与测试](build-and-test.md#生成独立应用)。只想玩源码请看[电脑试玩](host-setup.md)，手上已有 BIN 直接去[固件预览](simulator-testing.md#预览已有-bin)。

## 先检查现有环境

助手先确认正在操作创作者的电脑还是远端环境，记录系统、架构、终端、项目版本和当前改动。已有 Git 工程可运行 `git status --short --branch`，没有 Git 时核对[本机系统对应的活动 ZIP](../../offline.md)。保留 `ideas/`、原工程、其他版本的工具和代理设置。远端检查结果只能说明远端状态。

**只检查时不安装。** 需要安装时，先说明缺项、来源、影响范围及所需权限，按现有授权执行。只在必要时请创作者确认系统弹窗或授权。核验发行方和对应版本的签名或校验值，拒绝不匹配的包。不要写永久 PATH、覆盖其他工具链或降低系统安全策略。

工作坊在最外层运行 `bash start.sh doctor` 或 `& .\start.ps1 doctor`，只复查活动环境。需要出包时按[生成独立应用](build-and-test.md#生成独立应用)运行 `bin`。首次优先读取活动根目录的 `AICookie-M1-v0.6.0.zip`，缺少时从[工作坊 v0.6.0 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载。校验并安装到 `AICookie-Workshop/m1-v0.6.0/` 后可离线复用。

**以下是完整源码工程的维护者检查。** 在已激活的终端从新版仓库根目录执行。Windows 使用 `py -3` 或匹配环境中的 Python。不要用 v0.2.0 活动包内部的旧版命令判断新入口能否出包。先用 `python3 tools/m1_play/flow.py hardware` 核对已登记目标，以下以已确认的 1.2.1 IPS 为例。

```sh
python3 tools/m1_play/flow.py doctor --target build --hardware m1-121-ips
```

这个命令只检查构建所需的两项，不启动面板、不出包。看 `checks.kit` 和 `checks.idf`，缺项时退出码为 2。不要因此清理已有环境。

| 实际结果 | 接下来做什么 |
| --- | --- |
| 两项均为 `FOUND`，`preflight_ok` 为真 | 只要求检查就报告结果。已要求出包且套件与工具版本匹配时，直接到[构建与测试](build-and-test.md#生成独立应用) |
| `kit` 为 `MISSING` | 核对本版 `sdk/m1/` 是否含 game_sdk、game0 配置与分区表。若 `source` 是 `env` 或 `cli`，先验证旧覆盖路径，仅在本次调用取消失效覆盖后复查 |
| `kit` 为 `INCOMPATIBLE` 或 `DENIED` | 按 `detail` 分清局刷接口、像素转换、四槽分区或读取权限。保留旧 SDK。匹配版本待提供时说明具体缺件和受阻步骤，不自动修补驱动或索要内部访问权限 |
| `kit` 可用，`idf` 为 `UNAVAILABLE` | 按下方顺序先复用或激活，再按授权补缺。若 IDF 可用、套件有误，只处理套件 |

**当前交付状态**　[Game SDK v0.2.0 联调版](../../../sdk/m1/README.md)仅适配 M1 V1.1。固件预览另需面板和运行时，缺少预览资源时仍可独立构建。Windows 原生执行和掌机体验待验证。

## 单独检查 ESP-IDF

仅准备 IDF 或维护根目录 LVGL 练习时可运行 `python3 tools/aicookie.py doctor --activate`。查看 `practice_build` 和 `idf` 字段。该检查不能代替 M1 套件检查。仅维护练习工程时后续看[练习构建](build-and-test.md#根目录练习与仓库检查)。

## ESP-IDF 6.0.1 与 ESP32-S3

当前[探测工具](../../../tools/idf_env.py)读取根目录练习配置 [project.json](../../../project.json) 的 IDF 6.0.1。正式 M1 所需版本以匹配的 SDK 为准。预检通过仅说明当前工具能找到符合探测条件的环境。若版本要求不同，保留已有安装，待匹配工具就绪后再构建。

以下仅供维护者或明确需要完整 ESP-IDF 6.0.1 的开发者使用。工作坊首次安装直接走[现场验证](#现场先验证-s3-lite)。需要 Python 3.10 或更高，具体支持范围还取决于 EIM 版本和安装方式。优先使用匹配的独立 Python 环境。

### 查找与复用

1. 运行本次目标对应的检查。终端中找不到 `idf.py` 时，先查已选的 `IDF_PATH`、`IDF_TOOLS_PATH`、`IDF_PYTHON_ENV_PATH` 和已有安装记录。有乐鑫安装管理器 EIM 时运行 `eim list`。仅在标准安装目录或获授权的工作目录内查找，不遍历整盘。
2. 版本正确但未激活时，优先使用仓库的进程内检测。需要手动复核时，在 EIM 管理面板选择对应版本的 **Open IDF Terminal**，在其中运行 `idf.py --version` 并回到项目目录。支持 `eim run` 的版本还可用 `eim run "idf.py --version" v6.0.1`，末尾替换为 `eim list` 实际列出的标识。
3. 旧式 Mac 安装可在同一 shell 内执行下例。只对已确认为同一安装的目录使用这些路径，默认工具目录的安装不需要设置第一行。Windows 按 [Windows 激活方式](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/windows-start-project.html)操作，不能在 PowerShell 直接照抄 Bash 命令。

```bash
export IDF_TOOLS_PATH="$HOME/.espressif-v6.0.1"
. "$HOME/esp/esp-idf-v6.0.1/export.sh"
idf.py --version
```

应识别到 `ESP-IDF v6.0.1` 和 ESP32-S3 所需的 Xtensa、CMake、Ninja。只看到安装目录或版本号时，仍须重跑对应目标的检查。激活只影响当前进程及其子进程。助手每次另开终端时需在同一次调用内恢复环境并执行目标命令。

### 确实缺少时安装

先估算可用磁盘空间，工具链及缓存可能占用数 GB。保留其他 IDF 版本，选择仓库之外可写、路径短且无空格的独立安装目录，避免将已有其他版本的源码目录作为新安装目录。

| 系统 | 缺少 EIM 时的操作 |
| --- | --- |
| [macOS 官方步骤](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/macos-setup.html) | 按该页先检查主机依赖，已使用 Homebrew 时只补缺项。执行 `brew tap espressif/eim`，CLI 用 `brew install eim`，图形版用 `brew install --cask eim-gui`。没有 Homebrew 时可下载官方 EIM 并按指南补依赖 |
| [Windows 官方步骤](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/windows-setup.html) | 在原生 64 位 PowerShell 中运行 `winget install Espressif.EIM-CLI` 或图形版 `winget install Espressif.EIM`。没有 WinGet 时使用官方 EIM 下载。根据工具提示补装 Git、Python 等缺项 |

**选择一条路线即可。** 图形版选择 **Custom Installation**，明确选择 `v6.0.1` 和 `esp32s3`，避免默认安装其他版本。命令行版先用 `eim --version`、`eim install --help` 核对本机支持的参数，再按 [EIM 命令说明](https://docs.espressif.com/projects/idf-im-ui/en/latest/cli_commands.html)执行。

```sh
eim install -i v6.0.1 -t esp32s3
eim list
```

安装结束后在对应环境重跑开头的目标检查。若只有根工程练习检查通过，仍需单独核对 M1 套件。练习固件和应用 BIN 不可互换。

### 网络异常、安装中断与恢复

| 情况 | 处理 |
| --- | --- |
| GitHub 或工具归档下载失败 | 先看 EIM 是否仍在重试。确认失败后可按[乐鑫镜像说明](https://docs.espressif.com/projects/idf-im-ui/en/latest/troubleshooting.html)使用下方单次命令，仅影响这次安装 |
| 组件下载失败 | 首次构建可能还需取 LVGL 或音频组件。保留项目的依赖锁和可信缓存，核对[组件仓库与国内 CDN](https://docs.espressif.com/projects/idf-component-manager/en/latest/guides/faq.html)的访问情况，区分下载失败与编译失败 |
| 下载中断 | 记录报错、版本和已完成步骤，复查 `eim list`。保留已下载内容，排除磁盘、网络或权限问题后重试对应步骤。不要循环清空缓存、删除安装或修改全局 Git、代理和证书设置 |
| 离线 | 若有匹配系统、架构和 IDF 版本的官方离线包，按 [EIM 离线说明](https://docs.espressif.com/projects/idf-im-ui/en/latest/cli_installation.html)校验后，仅解开外层 ZIP，用 `eim install --use-local-archive "实际文件.zst"`。离线包的 Python 要求单独核对，项目依赖可能仍需缓存 |
| 无权限、用户取消、公司策略拦截 | 保留可运行的部分，说明受影响步骤及必要授权。获得权限后从失败处复验，不改系统安全策略 |
| 工程路径报错 | 若工具明确报路径不兼容，保留原作，另建英文无空格的临时工作副本，复核源码摘要。不要重建或覆盖用户已有工程 |

```sh
eim install -i v6.0.1 -t esp32s3 --idf-mirror https://git.espressif.com.cn --mirror https://dl.espressif.cn/github_assets
```

## 复验后返回原任务

在同一工作目录重跑本次目标的检查。报告复用或补齐的工具、版本和仍缺的部分。只要求诊断或环境准备时到此结束。已要求出包且预检通过时，继续[原作品的构建](build-and-test.md#生成独立应用)。保留已有改动，不另建作品，不进入设备安装。
