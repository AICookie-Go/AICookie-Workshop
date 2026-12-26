# 仓库与模块版本

[当前接力](README.md#当前接力) · [工作坊版本档案](README.md#版本档案) · [应用构建](v0.6.0.md) · [发布步骤](README.md#维护者怎样发布下一版)

**入口、活动包和 M1 构建包分别记版本。** Workshop v0.6.0 继续用 Workshop v0.2.0 活动包准备电脑。只有执行 `bin` 时才需要 M1 构建包。Mac 和 Windows 共用这份构建包，各自使用本平台的编译环境。

## 版本组合记录

| 工作坊入口 | 基础活动包 | M1 构建包 | 来源与范围 |
| --- | --- | --- | --- |
| [v0.6.0](v0.6.0.md) | Workshop v0.2.0 | [M1 v0.6.0](M1_VERSION) | 试玩模块仍为 v0.5.0，M1 按[硬件组合](../M1-BUILD.md#核对设备)编译 |
| [v0.5.0](v0.5.0.md) | Workshop v0.2.0 | [M1 v0.4.0](v0.4.0.md) | 试玩模块 v0.5.0，默认随 setup 获取 |
| [v0.4.0](v0.4.0.md) | [Workshop v0.2.0](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0)，按操作系统选择 | [Workshop v0.4.0 附件](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.4.0)中的 `AICookie-M1-v0.4.0.zip` | 移入 [Demoday 5cd4a17](https://github.com/AICookie-Go/AICookie-Demoday/commit/5cd4a17c2e5a4c6274dc80bd20c0c6a723e832f7) 的单文件 M1 V1.1 联调模块 |
| [v0.3.0](v0.3.0.md) | Workshop v0.2.0 | 无 | 从空白文件夹准备环境与试玩 |
| [v0.2.0](v0.2.0.md) | Workshop v0.2.0 | 无 | 工作坊按平台分发的首版活动包 |
| [v0.1.1](v0.1.1.md) 与 [v0.1.0](v0.1.0.md) | 未提供工作坊活动包 | 无 | 沿用 Demoday 早期历史 |

M1 v0.6.0 的 `module.json` 保留 `upstream` 指向 [Demoday v0.2.1](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.2.1) 的原始封装来源。旧 M1 v0.4.0 使用 Demoday v0.2.0。[Workshop v0.2.0](v0.2.0.md) 是工作坊首版活动包，两者只碰巧使用相同的版本号。发布附件以相应仓库的实际清单为准。

## 固定驱动版本

M1 驱动统一在私有仓库 `AICookie-Go/AICookie-M1-Firmware` 维护。Workshop 和 Demoday 各自选择版本。Workshop 随仓保存驱动，[锁文件](../sdk/m1.lock.json)记录 Firmware 标签、完整提交号、SDK 版本和逐文件 SHA-256。创作者沿用 Workshop 入口，无需访问私有仓库。

1. 维护者在 Firmware 仓库执行 `python3 tools/sync_sdk.py sync --tag game-sdk-v0.2.0 --target ../AICookie-Workshop` 比对当前版本。升级时替换为已确认的新标签，先查看差异，再在同一命令末尾加 `--write`。驱动修复先回 Firmware 发新标签，勿在本仓单改驱动或手改摘要。
2. 回到 Workshop，核对驱动、锁文件与[校验脚本](../tools/check_m1_sdk.py)的差异，运行 `python3 tools/check_m1_sdk.py` 离线验证。维护测试和 M1 打包都会校验。
3. M1 v0.6.0 只可按原清单复包。驱动变化须先更新 [M1 构建包版本](M1_VERSION)，按[独立打包步骤](#保持-workshop-可独立使用)复核。新版清单用 `sdk` 记录 Firmware 来源，`tooling_upstream` 记录构建工具来源。

## 模块入口

下表中的模块标签均指向 **AICookie-Go/AICookie-Demoday** 原始标签。Workshop 保留各模块的上游编号，另用自己的仓库版本记录入口和打包变化。模块标签标明来源，复现工作坊还需对应的启动脚本、S3 Lite 适配和实际附件。

| 模块 | Demoday 原始标签 | 本仓版本文件 | 内容与依赖 |
| --- | --- | --- | --- |
| [M1 Game SDK](../sdk/m1/README.md) | [game-sdk-v0.2.0](https://github.com/AICookie-Go/AICookie-Demoday/tree/game-sdk-v0.2.0/sdk/m1) | [sdk/m1/VERSION](../sdk/m1/VERSION) | 显示、按键、电池、音频、启动记录、默认配置和分区表。兼容条件见 [kit.json](../sdk/m1/kit.json) |
| [M1 构建工具](../tools/m1_play/README.md) | [m1-play-v0.3.0](https://github.com/AICookie-Go/AICookie-Demoday/tree/m1-play-v0.3.0/tools/m1_play) | [tools/m1_play/VERSION](../tools/m1_play/VERSION) | 预检、[单文件适配器](../tools/m1_play/open/README.md)、工程生成、镜像检查和报告 |
| [玩法运行模块](../main/play_runtime/README.md) | [play-runtime-v0.1.0](https://github.com/AICookie-Go/AICookie-Demoday/tree/play-runtime-v0.1.0/main/play_runtime) | [main/play_runtime/VERSION](../main/play_runtime/VERSION) | 编入应用的通用运行代码，随 SDK 和构建工具一起核对 |

**兼容范围**限 WLX-TMDCJ-M1 V1.1、ESP32-S3、ESP-IDF 6.0.1，按实物选择 Launcher 1.2.1 IPS、1.2.0 TN 或 IPS、1.1.0 TN 旧布局。板号与软件版本分别记录。V1.0 的电源、背光和辅助键不同，不得混用。固件预览资源与真机验收单独跟进。

## 如何查版本

- 查启动脚本时，记录它来自哪个 Workshop 标签或提交，核对[仓库版本](VERSION)。
- 在活动根目录用 `bash start.sh run tools/creator.py version` 或 `& .\start.ps1 run tools/creator.py version` 查的是试玩模块，显示 `0.5.0`。基础环境检查仍显示 `0.2.0`。
- 查实际出包时，打开活动根目录的 `builds/<本次目录>/build-report.json`。核对 `toolkit_version`、`game_sdk_version`、`m1_play_version`、`play_runtime_version`，并对照源码与 BIN 的 SHA-256、板型及编译环境。[活动构建入口](../tools/workshop_bin.py)另记录 `api_sha256` 和 `module_sha256`，分别对应作品接口文件和构建包内的模块清单。完整源码工程的版本读取逻辑见 [module_versions.py](../tools/module_versions.py)。

## 改动一个模块时

1. 记录上游提交、模块原始标签、对应目录和本仓差异。保留原版记录，单独核对 SDK、适配器、运行代码及其调用方。
2. 只更新实际变动的版本。修改入口或附件分发方式时注明与旧包的兼容关系。若改变模块行为，以独立版本记录本仓改动，保留上游来源。
3. 同步模块说明、版本文件和测试。按[模板](TEMPLATE.md)记录组合、实测与未验项。分别核对新建目录和已有活动目录，确认个人作品未被覆盖。
4. 发布前按授权核对标签、实际附件、摘要和取包路径。保留旧标签与 ZIP。撤回时恢复一整套已核对的组合，避免从不同版本拼接驱动。

## 保持 Workshop 可独立使用

按需要挑选上游变动，逐项审查版本差异和测试。保留本仓启动入口、精简环境、试玩与作品目录约定。上游不会自动同步，创作者的电脑也无需访问 Demoday。

1. 在维护分支比对上游固定提交和上表记录。单独检查板型、分区布局、作品接口及版本。若 `play.h` 变动，先确认与已发基础包是否兼容。保留本仓的 Lite 环境选择及旧套件依赖处理。
2. 核对[打包清单](../tools/lite/package_m1.py)和来源版本。在干净源码根目录运行 `python3 tools/lite/package_m1.py --output ../candidate`，按文件列表和摘要复核产物。不打包活动目录、个人源码、编译输出或设备资料。
3. 在两个原生启动脚本更新版本、ZIP、模块入口和清单的 SHA-256。把新版脚本摘要和固定标签同步到 [START.md](../START.md)。用 `python3 tools/lite/package_m1.py --output ../release --offline` 在新目录复包，再用 `python3 tools/aicookie.py test` 和 `python3 -m unittest discover -s tools/m1_play` 回归。
4. 用已发基础包验证清洁安装、旧版目录升级、断网复用、异常模块拒绝、源码回放和独立 BIN。按授权仅发布本次小包，复核匿名下载的字节和报告。无需更换未变的基础包。

## 电脑试玩扩展

[PREVIEW_VERSION](PREVIEW_VERSION) 记录试玩模块版本。基于 Demoday 4f88c27，适配工作坊启动脚本。见[使用说明](../WORKSHOP-PREVIEW.md)。设备服务尚未开放。

运行 `python3 -B tools/lite/package_preview.py --output <新空目录>`。按清单打包，内部 ZIP 按原始字节存储。若内容变化，审查版本号与目录，复核新摘要后同步两个启动脚本和 START.md，再在新目录复包。发布时仅需内层 `AICookie-Preview-v0.5.0-release.zip` 与摘要。外层 offline ZIP 同时标注当前入口使用的 M1 模块版本，供现场拷贝，基础包与 M1 仍独立提供。既有版本不覆盖。
