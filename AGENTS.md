# AICookie 工程协作

> v0.6.0 的 `setup` 继续获取并校验 v0.5.0 [电脑试玩扩展](WORKSHOP-PREVIEW.md)。首次准备或升级时运行一次。之后复用原活动目录，打开每次试玩实际打印的网址。联网与小存档仅限电脑端。

**先区分维护仓库与创作个人作品。** 继续仓库建设、做下一版或恢复中断的维护任务时，直接按[仓库维护](#仓库维护)接手。个人创作无需阅读迭代计划。

**现场首次开始**　按 [START.md](START.md) 在作者当前选定的本地空文件夹执行。识别系统与架构，只下载对应的入口脚本并校验。已有根目录脚本时先核对版本与摘要，不重复覆盖。由脚本下载、校验和解压匹配的 v0.2.0 活动包，或使用放在同层的完整 ZIP。不要克隆仓库或索取凭据。不要直接运行网络响应。只有咨询时不安装。

**工作目录**　首次在最外层运行 `bash start.sh setup` 或 `& .\start.ps1 setup`。环境在本地 `.aicookie/`，新作品在 `AICookie-Workshop/ideas/`。分开报告 ESP32-S3 验证和本机 C11 编译、链接、运行结果。内层旧手册的安装位置和入口只适用于上一版，使用本页与活动根目录生成的 AGENTS.md 继续。

确认 ESP32-S3、C11 和 Workshop Preview v0.5.0 三项通过后再问创意。已说过的需求原样保留，无需重复提问。只要求检查或安装时，报告后停止。只要求某一专项任务时按下表处理，不追加首次流程。已经正常用过的作品按原路径继续，不重装、不重建。

**按当前进度接手。** 新会话从本地 [README 入口表](README.md#我从哪里开始)选择与用户目标匹配的一行，已有工程无需再走首次引导。只取该步骤缺少的上下文。同一会话目标未变时沿用已有结果。遇到环境或工具故障，仅修复阻塞的环节，再回到原任务。允许独立完成的步骤继续做。反馈时说明已完成的阶段、作品版本、证据与下一步，不能把预检当作构建成功。

## 按任务选择

| 任务 | 需要的上下文 |
| --- | --- |
| 现场首次开始、换机或 S3 Lite 报错 | [活动引导](create/index.md)和[环境技能](skills/play-setup/SKILL.md)，仅恢复需要的步骤 |
| 续改指定作品 | 先看该文件及当前改动。保留未要求改变的界面、按键和规则。涉及接口再查 [play.h](tools/m1_play/open/play.h) |
| 备份、迁移或换电脑 | 只按[作品交接](docs/development/project-handoff.md)核对版本、源码、素材和用例。已收到交接指令时先验证原文件，不新建同名作品 |
| 新建作品或大改交互 | [原创技能](skills/m1-create/SKILL.md)和 [play.h](tools/m1_play/open/play.h)。只在作者要求改编时复制示例 |
| 修改原有双轨飞行关卡 | [m1-flight](skills/m1-flight/SKILL.md)，其他飞行创意按新作处理 |
| 加资源、语音、联网、存储或传感器 | 查[能力表](docs/sdk.md)和实际实现，区分现成接口、测试数据和待开发能力 |
| 原生工程、第三方 SDK、组件或 LVGL | [工程技能](skills/play-develop/SKILL.md)及对应组件。单文件约束仅适用于快速创作 |
| 试玩示例或已有作品 | 直接用[已有文件](examples/README.md#看一份示例)。电脑试玩缺工具才查[电脑试玩环境](docs/development/engineering/host-setup.md)。不新建作品，不读固件教程 |
| 只准备或诊断 M1 构建环境 | [环境技能](skills/play-setup/SKILL.md) → [固件环境](docs/development/engineering/environment-setup.md)。按诊断或安装的实际授权执行，报告结果即停 |
| 从选定源码生成 M1 BIN | 先看[活动目录出包](#生成-m1-应用)，再按[构建技能](skills/play-build/SKILL.md) → [构建与测试](docs/development/engineering/build-and-test.md)。首次或缺项才查[环境准备](docs/development/engineering/environment-setup.md)。只有明确要求预览时才继续预览 |
| 只预览已有 BIN | 直接去[固件预览](docs/development/engineering/simulator-testing.md#预览已有-bin)。不读编译教程，不要求源码或构建 SDK |
| 上机、排障、归档或贡献 | [按需选技能](skills/README.md)。M1 用[匹配工程](tools/m1_play/README.md)，根目录练习包禁用于 M1 |

## 本地作品

以下步骤只适用于新建、续改和源码试玩。用户只要求检查环境、出包或预览 BIN 时跳过。

- 先保护已有修改。Git 工程看 `git status --short --branch`。ZIP 工程直接看目录，包括 Git 默认忽略的 `ideas/`。只在作品不明确时用 `run tools/creator.py list` 查找，仍有歧义先确认。旧作先备份源码、用例和素材，只改指定作品，新作同名就停止。
- 本文的 `run …` 在 Mac 前加 `bash start.sh`，在 Windows PowerShell 前加 `& .\start.ps1`。其他教程或交接指令中 `python3 脚本 参数` 在活动环境改用同一入口的 `run 脚本 参数`。复用已有环境，无需全局安装技能。
- 审查源码和依赖后，用 `run tools/creator.py check ideas/my-play.c` 做主机检查，有[行为用例](docs/development/behavior-tests.md)时用 `test` 替代 `check`。用 `run workbuddy.py ideas/my-play.c` 试玩，换成实际文件名。仅重启自己确认的进程。
- 交代路径、版本、操作、实际结果和未测项。主机回放和浏览器反馈分开记录。普通创作停在本机。系统安装、上传、Git 推送、设备操作和公开发布分别依授权执行。

## 生成 M1 应用

- 仅在作者要求出包时使用。按[设备选择表](M1-BUILD.md#核对设备)核对主板、屏幕、Launcher 和分区。1.2.0 有 TN 和 IPS 两种，未知时先确认。现有作品按[原作升级](M1-BUILD.md#给原开发助手的提示词)备份与核对，不改玩法。核对作品名、实际文件和当前修改。只读咨询、电脑试玩和手上已有 BIN 的预览均跳过本步。先对可信源码做同名测试或链接检查。保留原活动包、环境和全部作品。
- 已有 v0.3.0 至 v0.5.0 入口先按 [START.md](START.md#已有-v030-活动文件夹) 另存并校验新版入口，保留原脚本。后续命令中的脚本名换成 `start-060.sh` 或 `start-060.ps1`。
- 以下以已核对的 1.2.1 IPS 为例，其他组合替换 --hardware 值。始终在活动目录最外层调用 `bash start.sh bin ideas/foo.c --hardware m1-121-ips` 或 Windows PowerShell 的 `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips`。参数相对 `AICookie-Workshop/`，可改为 `examples/original/stopwatch.c`。不要对着作者的旧作另建示例。无需切换仓库或直接调用内层旧版打包命令。
- 入口优先使用旁边的 `AICookie-M1-v0.6.0.zip`，缺少时从本仓 v0.6.0 Release 取得并校验。安装到 `AICookie-Workshop/m1-v0.6.0/` 后离线复用。校验失败时停止，保留原文件并核对[现场备用包](docs/offline.md)。
- 按[构建技能](skills/play-build/SKILL.md)核对 `builds/` 下本次独立目录里的 `<作品名>-<硬件编号>.bin` 和 `build-report.json`。报告两份文件的实际路径、源码与应用摘要、硬件编号、屏参与分区摘要、大小和未测项。仅交付 M1 V1.1 独立应用，不自动调用预览、上传、安装或刷机。Windows 原生运行、真机体验分别验收。
- 编译失败时查看本次 `build.log` 中第一条 `play.c` 报错，先确认任务是否允许改动源码。只迁移屏驱时保留原作并报告具体错误，允许修改时另存修复副本重试。例如 `snprintf` 可能截断时，按显示文本的最大长度增大缓冲区并预留终止符。不要关闭 `-Werror`，不要拿旧包交付。

## 仓库维护

1. 从 [iterations/README.md 的当前接力](iterations/README.md#当前接力)恢复，检查当前分支、提交、未提交改动或 ZIP 版本。换会话、历史被压缩时同样适用。旧对话摘要只作线索。
2. 只看[版本计划](iterations/PLAN.md)对应条目和[工作记录](iterations/WORKLOG.md)末条。涉及方向取舍再看[建设目标](iterations/GOAL.md)与有关决定。若证据冲突，先读实际代码与结果，保留他人的修改。
3. 按最新需求明确本次目标、要验证的结果和停止位置，从上次未完成处继续。计划中的能力、发布或设备动作不代表已实现或已授权。
4. 有实质进展或准备暂停时，把当前结果、未验项、阻塞与第一步恢复动作写回接力表，并在工作记录末尾追加检查点。不要等整轮结束才记录。原编号不变，改方向时说明原因和替代关系。不要记录个人源码、凭据和未脱敏日志。

仅在维护公共工具时运行 `python3 tools/aicookie.py test` 和相关测试。涉及根固件再按[工程说明](docs/development/engineering/build-and-test.md#根目录练习与仓库检查)构建。

发布时按[版本步骤](iterations/README.md#维护者怎样发布下一版)新增独立记录，保留旧标签。排障时可用 `python3 tools/creator.py version` 确认工具链版本，另记实际提交号或 ZIP 摘要。
