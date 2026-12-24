# M1 构建与测试

**线下工作坊**　首次运行的 `setup` 只用最小 S3 程序验证编译，并另查电脑试玩工具。参与者可直接[回到创作](../../../WORKBUDDY.md#第一次说什么)。S3 探针、根目录练习和 M1 独立应用分别记录。只有最后一项才是 Launcher 的安装候选。

已有作品源码，想得到 Launcher 可用的独立应用候选时，从这里开始。只预览现成镜像请直接看[已有 BIN](simulator-testing.md#预览已有-bin)。仅做电脑试玩请回到[作品验证](../behavior-tests.md)。

**首次出包、换机或缺工具**　先看[固件环境准备](environment-setup.md#先检查现有环境)。已有可用环境时直接构建，命令会自行检查 SDK 和 IDF。当前正式 SDK 待补齐，文件缺失时不会产生真实 BIN。

## 生成独立应用

1. 在工程根目录选定实际的 `ideas/*.c`。如目标有歧义，先按[本地作品规则](../../../AGENTS.md#本地作品)列出作品并确认。有试玩记录时比对源码 SHA-256，版本已变就保留变更、说明差异。不要自动切回示例、要求重做作品或重复试玩。
2. 先核对[构建环境](environment-setup.md#先检查现有环境)。正式板级 SDK 缺失或不兼容时，说明缺项并保留当前作品。匹配后才继续。只编译受信任的工程。首次构建可能下载依赖，按授权范围执行。
3. 已配置活动工具时，选择下面对应系统的命令，替换真实文件名。只生成 BIN 时不启动面板。明确要求同时构建与预览时才在命令末尾追加 `--preview --open`。

```bash
bash tools/workshop.sh run tools/m1_play/flow.py build --source ideas/light-box.c
```

```powershell
& .\tools\workshop.ps1 run tools/m1_play/flow.py build --source ideas/light-box.c
```

**维护者使用完整环境时**，可以在已激活的终端用下方命令代替。两种环境选一种，不要重复构建。Windows 使用已验证的 Python。

**只生成 BIN**　不要求安装固件面板、运行时或连接设备。

```sh
python3 tools/m1_play/flow.py build --source ideas/light-box.c
```

**用户同时要求构建和预览**　生成 BIN 成功以后才进入预览。若已执行上面的命令，直接用已有 BIN 预览，不要再编一次。

```sh
python3 tools/m1_play/flow.py build --source ideas/light-box.c --preview --open
```

## 核对本次结果

| 看到的结果 | 如何处理 |
| --- | --- |
| 预检返回缺项，尚未编译 | 按[对应缺项](environment-setup.md#先检查现有环境)处理。继续原请求，保留已有源码和当前可用试玩 |
| 已打印工程位置，编译失败 | 查看本次工程的 `build.log` 首个有效错误。工具故障回环境页，源码错误只修对应作品。旧文件不能当成本次产物 |
| 构建成功 | 取本次 `Project` 目录下的 `build-report.json` 和 `game0/build/authored_play.bin`。核对 `source_sha256`、`file`、`bytes`、`sha256` 和 `partitions_sha256`，确认 `target` 为 `esp32s3`。应用仍待上机验收 |
| 已出包，只有预览失败 | 即使组合命令退出码非零也保留已核对的 BIN 和报告。修复缺件后转[预览已有 BIN](simulator-testing.md#预览已有-bin)，无需重新构建 |

默认输出在用户目录 `.aicookie/plays/` 下，每次使用新工程。需要独立复核摘要时，macOS 用 `shasum -a 256 "实际文件"`，PowerShell 用 `Get-FileHash -Algorithm SHA256 "实际文件"`，分别核对源码与 BIN。仅向创作者交付本次应用、路径与验证结果。容量限制还需核对[平台规则](../../platform/内容包格式与上架.md)和实际 Launcher。禁止用根目录练习镜像代替，忽略通用的整机烧录提示。到此结束，安装和公开发布另需授权。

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
