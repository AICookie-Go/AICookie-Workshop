# S3 Lite · 现场安装包

创作者请打开一个空白活动文件夹，给 WorkBuddy 发送[首次指令](../../README.md#复制给-ai)。助手按[启动指引](../../START.md)下载入口并获取匹配的完整 ZIP。入口将工具放在活动文件夹的 `.aicookie/`。在线取包需要 GitHub。预先在同一文件夹提供[启动脚本和对应平台的 ZIP](../../docs/offline.md)即可离线准备 S3 Lite。离线生成应用还需要下方的 M1 构建包。WorkBuddy 对话需要网络。普通 Git 源码快照不含本目录下的 `payload/`。

## 包里有什么

| 部分 | 版本与范围 |
| --- | --- |
| 设备侧编译 | [ESP-IDF v6.0.1](https://github.com/espressif/esp-idf/tree/8c19b156084a0753687347cca1f5355782893533) 源码子集、Xtensa GCC esp-15.2.0_20251204。针对 ESP32-S3、Picolibc、无 LTO。去除其他芯片的部分库、调试工具、示例和测试 |
| 组件 | [LVGL 8.4.0](https://components.espressif.com/components/lvgl/lvgl/versions/8.4.0) 与 [esp_codec_dev 1.5.11](https://components.espressif.com/components/espressif/esp_codec_dev/versions/1.5.11) 来自乐鑫组件缓存。禁用联网组件解析，预置本地源码。LVGL 示例和演示未打包 |
| 构建工具 | [CPython 3.11.15](https://github.com/astral-sh/python-build-standalone/releases/tag/20260414)、CMake 3.30.2、Ninja 1.13.0 及[锁定依赖](../../tools/lite/WHEELS.md) |
| 电脑试玩 | [Zig 0.14.1](https://ziglang.org/download/) 的 C11 编译器。通过工作坊入口选用，检查编译、链接和运行。与 Xtensa 编译器分开 |
| M1 构建包 | 首次出包单独获取，包含 [M1 V1.1 SDK](../m1/README.md) 和匹配的构建工具。两个系统共用，详见[模块组合](../../iterations/MODULES.md) |
| 单独验证 | [固件预览套件](../preview/README.md) 和掌机验收另行准备。最小程序和根工程练习固件均禁止用于 M1 安装 |

## 缓存与检查

- v0.6.0 从活动根目录的 start 脚本启动，自动设置本次会话的 `AICOOKIE_WORKSHOP_HOME`。入口锁定 v0.2.0 活动包，内层工具报告 0.2.0 属于预期行为。
- 仅在直接使用旧版内层脚本时，环境按[清单](../../tools/lite/manifest.json)摘要分目录。Mac 默认在 `~/.aicookie/workshop/`，Windows 默认在 `%LOCALAPPDATA%\AIC\`。建议预留至少 3 GiB，工程与环境使用英文无空格短路径。默认目录不合适时，在当前终端设置 `AICOOKIE_WORKSHOP_HOME` 为工程外可写绝对路径，例如 Windows 的 `D:\AIC`。后续使用同一设置。
- `setup` 首次核对各包 SHA-256，按锁文件离线安装，构建最小应用并验证 ESP32-S3 镜像头、各段与摘要。编译记录在环境目录的 `probe.log`。再次运行复核工具和既有镜像。每次单独跑本机 C11 测试。只改变子进程的工具路径。
- `doctor` 不安装。只检查版本、工具、上次镜像与本机 C11。若平台、文件或校验不符，保留作品，换取完整活动包或换用新的环境目录。系统若限制脚本运行，请按组织的授权流程处理，保留安全设置。
- `run` 使用已安装的工具执行仓内脚本，不回退到其他 IDF。续改示例见[WorkBuddy 指南](../../WORKBUDDY.md)。运行前先审查脚本与 C 源码。

## 给自己的作品生成 BIN

先核对[设备选择表](../../M1-BUILD.md#核对设备)，示例仅适用于 1.2.1 IPS。原有 v0.3.0 至 v0.5.0 活动目录按 [START.md](../../START.md#已有-v030-活动文件夹) 另存新版入口，将下文脚本名换成 `start-060.sh` 或 `start-060.ps1`，保留 v0.2.0 工具环境和已有作品。完成 `setup` 后，在活动目录最外层执行 `bash start.sh bin ideas/foo.c --hardware m1-121-ips` 或 `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips`。把 `ideas/foo.c` 换成实际作品，也可用 `examples/original/stopwatch.c` 检查。

首次 `bin` 优先读取启动脚本旁的 `AICookie-M1-v0.6.0.zip`，没有时从[工作坊 v0.6.0 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)取得。通过校验后安装到 `AICookie-Workshop/m1-v0.6.0/`，后续构建可离线复用。出包目录为 `builds/<本次独立目录>/`，取 `<作品名>-<硬件编号>.bin` 和 `build-report.json`。仅适用 M1 V1.1 用户槽，构建不刷机、不上传。Windows 原生执行和掌机体验待验。

## 维护者制包

1. 从清单下载两个系统的 Python 和 Zig 原始归档，按清单文件名放入仓外的 `../payload/`。对照官方发行文件 SHA-256。Xtensa 上游链接与摘要见 [Mac](../../tools/lite/xtensa-macos-arm64.json) 和 [Windows](../../tools/lite/xtensa-windows-x64.json)，分别用 `python3 tools/lite/pack_xtensa.py 原始归档 --out ../payload` 生成。Mac 归档已用官方原包独立复核。按[依赖制包说明](../../tools/lite/WHEELS.md)生成两个 wheels 包。
2. 使用含子模块的干净 IDF 和相同版本组件缓存。运行 `python3 tools/lite/pack_idf.py IDF目录 LVGL目录 CODEC目录 约束文件 ../payload/idf-6.0.1.tar.xz`。约束文件为 `espidf.constraints.v6.0.txt`。脚本保留 IDF 许可，用版本文件和 CMake 源码读取版本，关闭归档的 Git 查找。组件 CHECKSUMS.json 的 SHA-256 分别为 `06ab819c264c4309f6969f07054f6839fd52003f7d4a0b0b22bc43060507f358` 和 `8d6eb3a93b3de9e5363f9f637c4947469003bbc644066149556081d6dc920dc6`。
3. 核对来源、版本、许可、归档 SHA-256 和脚本中的 Python 固定摘要。发布范围变动前复核对应源码提供和再分发条件。不得加入凭据、个人作品和未获准的硬件资料。新版本先更新清单与引导，再从已提交版本运行 `python3 tools/lite/package.py --payload ../payload --output ../dist`，输出目录用新目录。上述步骤只生成基础工具包。已发布的 v0.2.0 活动包保留原样，M1 构建包独立维护。
4. 用 `SHA256SUMS.txt` 复核成品。在干净目录分别试装、复用、做秒表回放和浏览器按键测试，按[版本记录](../../iterations/README.md)分列已测平台。只从受控渠道分发完整包和校验文件。
