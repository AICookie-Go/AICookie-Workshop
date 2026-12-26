# 从这里接手创作者仓库

**工作坊入口 [v0.6.0](v0.6.0.md)**　·　[模块版本](MODULES.md)　·　[配套活动包 v0.2.0](v0.2.0.md)　·　[长期目标与仓库分工](GOAL.md)　·　[版本计划](PLAN.md)　·　[工作记录](WORKLOG.md)　·　[回到创作](../README.md)

给后续维护者和 AI 助手。换会话或上下文压缩后，从本页恢复。只创作个人作品时，直接按[创作入口](../README.md#我从哪里开始)继续。

## 当前接力

| 项目 | 本次交接 |
| --- | --- |
| 目前做到哪里 | [v0.6.0](v0.6.0.md) 提供四种 M1 屏驱与分区组合。沿用 v0.2.0 活动包、v0.5.0 试玩包。新安装与旧作分别见 [START](../START.md) 和[原作升级](../M1-BUILD.md) |
| 驱动维护 | [按 Firmware 标签同步](MODULES.md#固定驱动版本)，当前锁定 game-sdk-v0.2.0。v0.6.0 构建包和离线包字节不变。升级须另定 M1 构建包版本 |
| 唯一在推进的目标 | [按实物选择屏驱](PLAN.md#按实物选择屏驱)，旧作用原源码重编，保留旧模块与报告 |
| 下一步 | 在已确认 IPS 的 1.2.1 与原 TN 机上分别验证同一份原作，另测 Windows x64 和在线安装 |
| 怎么算通过 | 原作摘要不变，报告的硬件、屏参、分区与实际目标一致，实屏亮度、色序、按键、声音和双键返回逐项记录 |
| 阻塞与可继续项 | 1.2.0 同号有两种屏。若不明，先核对装机记录与分区，仍可在电脑试玩 |
| 本轮不做 | 不更新个人作品或设备，不复用旧 TN 镜像，不将电脑联网和存档部署到掌机 |

## 换会话怎样恢复

1. **先看实际版本。** 在本地运行 `git status --short --branch`、`git log -3 --oneline --decorate`。仓库入口读 [VERSION](VERSION)。另记活动包内的 `AICookie-Workshop/iterations/VERSION` 和 ZIP 摘要。涉及 M1 时核对[模块版号](MODULES.md)与当次构建报告。旧标签里的接力表只描述当时状态。
2. **只读当前任务。** 看上表、[计划](PLAN.md)对应小节和[工作记录](WORKLOG.md)末条。方向不清再查[长期目标](GOAL.md)和相关决定。现场与记录不一致时先比对具体差异，保留未提交修改。
3. **从第一项未验证的动作继续。** 先确认当前需求仍然有效，报告正在做什么、上次证据和本次停止条件。已有结果可复用，不因更换助手重跑全部步骤。
4. **完成一小步或准备暂停时写回。** 在本页更新目标、证据、阻塞和下一步，在工作记录末尾追加检查点。若中断，留下分支、已提交基线、未提交文件及可恢复的第一条命令。没有推送或发布授权时只做本地记录。

可直接给下一位助手的指令

```text
继续维护 AICookie-Workshop。先读 AGENTS.md 和 iterations/README.md 的当前接力，
对照本地版本、PLAN.md 对应小节与 WORKLOG.md 末条。只推进当前一条路径。
保留已有修改，完成或暂停前写回证据、未验证项和下一步。
```

## 版本档案

入口脚本、活动包、作品、M1 SDK 和 Launcher 各自记版本。v0.1.x 归档在 Demoday。Workshop 的入口版本与配套活动包可以不同。完整活动包以指定 Release 的实际附件为准，源码 ZIP 缺少现场需要的二进制资源。

| 版本 | 改了什么 | 取得同一版 |
| --- | --- | --- |
| [v0.6.0](v0.6.0.md) · 2026-12-26 | 按主板、屏和分区重建独立应用，保护原作 | [源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.6.0) · [出包模块及离线增量](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0) |
| [v0.5.0](v0.5.0.md) · 2026-12-25 | 活动目录内自动准备试玩模块与多作品预览 | [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.5.0) · [模块对照](MODULES.md) |
| [v0.4.0](v0.4.0.md) · 2026-12-24 | 按需取得 M1 构建包，从单文件源码生成 V1.1 应用候选 | [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.4.0) · [M1 构建包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.4.0) · [配套关系](MODULES.md) |
| [v0.3.0](v0.3.0.md) · 2026-12-24 | 先打开空白活动目录，WorkBuddy 按平台取包、校验并在原目录续改 | [入口说明](../START.md) · [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.3.0) · [配套活动包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) |
| [v0.2.0](v0.2.0.md) · 2026-12-24 | S3 Lite 现场准备、电脑试玩检查和分系统活动包 | [Release 附件](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) · [源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.2.0) |
| [v0.1.1](v0.1.1.md) · 2026-12-24 | 长期建设方向、版本顺序、任务中断恢复与记录检查 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.1) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.1.zip) |
| [v0.1.0](v0.1.0.md) · 2026-12-24 | 按任务开始创作、检查本机环境、分开构建与预览、保留交接信息 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.0) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.0.zip) |
| [编号前的记录](../docs/CHANGELOG.md#创作者仓库首轮迭代) | 最初导入、单文件工作台、示例与行为回放 | [基线 71262a7](https://github.com/AICookie-Go/AICookie-Demoday/tree/71262a7066558f1f670c82a0bdf32a9ba0cfa472) |

## 查看和切换版本

- 入口版本查仓库 [VERSION](VERSION)。在活动根目录执行 `bash start.sh run tools/creator.py version` 或 `& .\start.ps1 run tools/creator.py version` 查询的是解压后的工具链版本。v0.3.0 和 v0.4.0 入口配套的基础工具链均预期显示 0.2.0。v0.5.0 和 v0.6.0 入口的试玩查询均返回 0.5.0，基础环境仍为 v0.2.0。实际 M1 构建模块另查本次报告。
- 要复现问题，另记 `git rev-parse HEAD`、本地改动或 ZIP 摘要。`main` 会继续前进，活动和复测请用指定标签。
- 升级或回到旧版时，先[备份个人作品](../docs/development/project-handoff.md)，在新文件夹解压目标版本，复制一份作品验证。保留原目录。仓库 ZIP 不含你的 `ideas/`。

## 维护者怎样发布下一版

1. 从[计划](PLAN.md)选择一个用户目标，先复现，记录它关联的 R 或 S 编号。保留其他任务的原编号和验证结果。
2. 在独立分支改动。兼容修复递增末位，增加能力递增中位，破坏兼容性时先提供迁移说明。版本号采用 `主版本.次版本.修订号`。
3. 更新 `VERSION` 和[仓内清单](../tools/lite/manifest.json)的版本，登记[模块来源和组合](MODULES.md)，按[模板](TEMPLATE.md)新增单独的 `vX.Y.Z.md`。同步本页、[工作记录](WORKLOG.md)、首页、[变更索引](../docs/CHANGELOG.md)和计划。新版本留新记录，旧版本按标签查原文。
4. 执行[仓库回归](../docs/development/ci/CI-validation.md)。只更新入口时锁定配套 ZIP 的版本和 SHA-256，复测在线取包与本地复用。若仅新增两平台共用的 M1 构建包，单独校验该附件与旧活动包组合。更新基础二进制资源时再为两个平台制作新版活动包，分系统验证。
5. 经授权同步主分支和对应标签，写清入口与活动包的版本关系。新增活动包时，将两个 ZIP 和校验资料单独作为 Release 附件，核对下载结果和授权范围。原有标签和附件保持不变。

普通作品修改无需阅读本目录或更新版本号。
