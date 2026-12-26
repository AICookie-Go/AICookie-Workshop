# M1 构建与测试

**线下工作坊**　首次运行的 `setup` 只用最小 S3 程序验证编译，并另查电脑试玩工具。参与者可直接[回到创作](../../../WORKBUDDY.md#第一次说什么)。S3 探针、根目录练习和 M1 独立应用分别记录。只有最后一项才是 Launcher 的安装候选。

已有作品源码，想得到 Launcher 可用的独立应用候选时，从这里开始。只预览现成镜像请直接看[已有 BIN](simulator-testing.md#预览已有-bin)。仅做电脑试玩请回到[作品验证](../behavior-tests.md)。

**首次出包、换机或缺工具**　先看[固件环境准备](environment-setup.md#先检查现有环境)。已用过 v0.3.0 至 v0.5.0 的作者请按[升级说明](environment-setup.md#旧版工程如何升级)另存新版入口，命令中的脚本名换成 `start-060.sh` 或 `start-060.ps1`。沿用 v0.2.0 活动包和已有作品。

## 生成独立应用

1. 先按[设备选择表](../../../M1-BUILD.md#核对设备)核对 M1 V1.1 引脚、屏幕、Launcher 和分区。示例仅适用 1.2.1 IPS。旧作需按[原作升级步骤](../../../M1-BUILD.md#给原开发助手的提示词)备份和复核。若未指定作品，按[本地作品规则](../../../AGENTS.md#本地作品)列出作品并确认。核对已有试玩记录与源码摘要，版本已变就保留修改、说明差异。不要自动切回示例或重复试玩。
2. 确认已完成 `setup`，对可信源码做同名测试或链接检查，再在最外层活动目录按系统选择一条命令。将 `ideas/foo.c` 换成实际作品路径，参数从 `AICookie-Workshop/` 起算。要单独验证原版秒表时可换成 `examples/original/stopwatch.c`。

```bash
bash start.sh bin ideas/foo.c --hardware m1-121-ips
```

```powershell
& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips
```

首次 `bin` 优先取活动根目录的 `AICookie-M1-v0.6.0.zip`，缺少时从[工作坊 v0.6.0 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载。校验后安装到 `AICookie-Workshop/m1-v0.6.0/`，后续可离线复用。此步骤只生成本地应用，完成后直接[核对结果](#核对本次结果)。

**维护者使用完整环境时**，可从新版完整仓库根目录在已激活的终端执行以下命令。不要在 v0.2.0 活动包内部照抄。Windows 使用匹配的 Python。

**只生成 BIN**　不要求安装固件面板、运行时或连接设备。

```sh
python3 tools/m1_play/flow.py build --source examples/original/stopwatch.c --hardware m1-121-ips
```

**用户同时要求构建和预览**　生成 BIN 成功以后才进入预览。若已执行上面的命令，直接用已有 BIN 预览，不要再编一次。

```sh
python3 tools/m1_play/flow.py build --source examples/original/stopwatch.c --hardware m1-121-ips --preview --open
```

## 核对本次结果

工作坊入口会为每次构建单独创建目录。核对活动根目录 `builds/<本次目录>/<作品名>-<硬件编号>.bin` 和同目录的 `build-report.json`。例如 `ideas/foo.c` 对应 `foo-m1-121-ips.bin`。只交付本次命令校验通过的文件。

报告中的 `board` 应匹配 M1 V1.1，`target` 为 `esp32s3`，同时复核 `app_version`、`hardware`、`panel`、`lcd_init_sha256`、`launcher_reference`、`layout` 与 `partition_sector_sha256`。核对 `file`、`bytes`、`sha256`、`partitions_sha256` 和 `limit_bytes`。本版[构建套件](../../../sdk/m1/README.md)限制为 2,400,000 字节。应用编译通过仍需单独验证掌机体验，Windows 原生执行待验证。

| 看到的结果 | 如何处理 |
| --- | --- |
| 预检返回缺项，尚未编译 | 按[对应缺项](environment-setup.md#先检查现有环境)处理。继续原请求，保留已有源码和当前可用试玩 |
| 已打印工程位置，编译失败 | 查看本次 `build.log`。遇到 `play.c` 报错，从第一条开始，修复对应的作品源码再重试。例如 `snprintf` 提示可能截断时，按最大显示长度增大缓冲区并预留终止符。不要关闭 `-Werror`。工具故障回环境页排查 |
| 使用维护者命令直接构建成功 | 查看本次 `Project` 目录的 `build-report.json` 和 `game0/build/authored_play.bin`，按上方字段核对 |
| 已出包，只有预览失败 | 即使组合命令退出码非零也保留已核对的 BIN 和报告。修复缺件后转[预览已有 BIN](simulator-testing.md#预览已有-bin)，无需重新构建 |

维护者直接调用 `flow.py` 时，默认输出在用户目录 `.aicookie/plays/` 下，每次使用新工程。需要独立复核摘要时，macOS 用 `shasum -a 256 "实际文件"`，PowerShell 用 `Get-FileHash -Algorithm SHA256 "实际文件"`，分别核对源码与 BIN。仅向创作者交付本次应用、路径与验证结果。容量限制还需核对[平台规则](../../platform/内容包格式与上架.md)和实际 Launcher。禁止用根目录练习镜像代替，忽略通用的整机烧录提示。到此结束，安装和公开发布另需授权。

## 根目录练习与仓库检查

仅在明确维护仓库或 LVGL 练习工程时查看。这里的命令不会把个人作品打包为 M1 应用。缺 IDF 时可[单独检查](environment-setup.md#单独检查-esp-idf)。

| 命令 | 实际覆盖 |
| --- | --- |
| `python3 tools/creator.py check examples/original/glow.c` | 主机编译和链接该文件，返回源码摘要，不启动作品 |
| `python3 tools/aicookie.py test` | 根目录配置、主机测试、引脚和文档等静态检查 |
| `python3 -m unittest discover -s tools/m1_play` | 原有 WorkBuddy 工作流回归，含本机回环测试和模拟串口夹具。完整用例需要类 Unix 环境 |
| `python3 tools/aicookie.py list` | 核对根 LVGL 工程选中的入口 |
| `python3 tools/aicookie.py build` | 激活 ESP-IDF 6.0.1 后构建当前练习，核对 Xtensa ELF，生成练习镜像与报告 |
| `python3 tools/aicookie.py verify` | 对比镜像及已有报告，排查源码入口切换后误用旧包 |

兼容 `bash tools/validate.sh --static` 与 `bash tools/build_all.sh`。脚本会复用匹配配置的构建目录。版本或配置变更时按诊断保留旧产物后再重配。构建报告位于 `build/practice-report.json`。报告不证明真机通过，练习产物均不可安装至 M1。

构建、主机、交互、设备结果分列。静态检查没有验证中文字形覆盖、全部禁用接口、平台审核或设备行为。
