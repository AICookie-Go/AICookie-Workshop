# 从这里接手创作者仓库

**工作坊入口 [v0.4.0](v0.4.0.md)**　·　[模块版本](MODULES.md)　·　[配套活动包 v0.2.0](v0.2.0.md)　·　[长期目标与仓库分工](GOAL.md)　·　[版本计划](PLAN.md)　·　[工作记录](WORKLOG.md)　·　[回到创作](../README.md)

给后续维护者和 AI 助手。换会话或上下文压缩后，从本页恢复。只创作个人作品时，直接按[创作入口](../README.md#我从哪里开始)继续。

## 当前接力

| 项目 | 本次交接 |
| --- | --- |
| 目前做到哪里 | [v0.4.0](v0.4.0.md) 引入 Demoday 的 M1 V1.1 联调模块。环境与试玩继续用 [Workshop v0.2.0 活动包](v0.2.0.md)，`bin` 单独取 [M1 构建包](MODULES.md#版本组合记录) |
| 唯一在推进的目标 | [单文件应用构建](PLAN.md#单文件应用构建) · 选定一份已试玩源码，生成对应的 M1 V1.1 应用 BIN 和构建报告。关联 R01、R02、R09、R10、R17、S06、S08 |
| 下一步 | Apple 芯片 Mac 已验证出包和复用。按[本版命令](v0.4.0.md#使用变化)在原生 Windows x64 执行 `bin`，记录取包结果、版本、源码摘要与镜像校验 |
| 怎么算通过 | 首次准备和电脑试玩不获取 M1 构建包。生成 BIN 时源码摘要、应用头版本、模块组合、分区和文件校验相符，已有作品保持原样。按系统记实测与未测 |
| 阻塞与可继续项 | 未取到匹配附件时保留原作并核对入口版本与文件摘要，源码试玩可继续。Windows 原生和真机仍待验。独立应用构建不依赖固件预览器 |
| 本轮不做 | 不更换 v0.2.0 活动包，不自动上传或刷机。V1.0 板、固件预览、Launcher 实际返回与异常回退均不计入构建验收 |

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
| [v0.4.0](v0.4.0.md) · 2026-12-24 | 按需取得 M1 构建包，从单文件源码生成 V1.1 应用候选 | [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.4.0) · [M1 构建包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.4.0) · [配套关系](MODULES.md) |
| [v0.3.0](v0.3.0.md) · 2026-12-24 | 先打开空白活动目录，WorkBuddy 按平台取包、校验并在原目录续改 | [入口说明](../START.md) · [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.3.0) · [配套活动包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) |
| [v0.2.0](v0.2.0.md) · 2026-12-24 | S3 Lite 现场准备、电脑试玩检查和分系统活动包 | [Release 附件](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) · [源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.2.0) |
| [v0.1.1](v0.1.1.md) · 2026-12-24 | 长期建设方向、版本顺序、任务中断恢复与记录检查 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.1) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.1.zip) |
| [v0.1.0](v0.1.0.md) · 2026-12-24 | 按任务开始创作、检查本机环境、分开构建与预览、保留交接信息 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.0) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.0.zip) |
| [编号前的记录](../docs/CHANGELOG.md#创作者仓库首轮迭代) | 最初导入、单文件工作台、示例与行为回放 | [基线 71262a7](https://github.com/AICookie-Go/AICookie-Demoday/tree/71262a7066558f1f670c82a0bdf32a9ba0cfa472) |

## 查看和切换版本

- 入口版本查仓库 [VERSION](VERSION)。在活动根目录执行 `bash start.sh run tools/creator.py version` 或 `& .\start.ps1 run tools/creator.py version` 查询的是解压后的工具链版本。v0.3.0 和 v0.4.0 入口配套的基础工具链均预期显示 0.2.0。实际 M1 构建模块另查本次报告。
- 要复现问题，另记 `git rev-parse HEAD`、本地改动或 ZIP 摘要。`main` 会继续前进，活动和复测请用指定标签。
- 升级或回到旧版时，先[备份个人作品](../docs/development/project-handoff.md)，在新文件夹解压目标版本，复制一份作品验证。保留原目录。仓库 ZIP 不含你的 `ideas/`。

## 维护者怎样发布下一版

1. 从[计划](PLAN.md)选择一个用户目标，先复现，记录它关联的 R 或 S 编号。保留其他任务的原编号和验证结果。
2. 在独立分支改动。兼容修复递增末位，增加能力递增中位，破坏兼容性时先提供迁移说明。版本号采用 `主版本.次版本.修订号`。
3. 更新 `VERSION` 和[仓内清单](../tools/lite/manifest.json)的版本，登记[模块来源和组合](MODULES.md)，按[模板](TEMPLATE.md)新增单独的 `vX.Y.Z.md`。同步本页、[工作记录](WORKLOG.md)、首页、[变更索引](../docs/CHANGELOG.md)和计划。新版本留新记录，旧版本按标签查原文。
4. 执行[仓库回归](../docs/development/ci/CI-validation.md)。只更新入口时锁定配套 ZIP 的版本和 SHA-256，复测在线取包与本地复用。若仅新增两平台共用的 M1 构建包，单独校验该附件与旧活动包组合。更新基础二进制资源时再为两个平台制作新版活动包，分系统验证。
5. 经授权同步主分支和对应标签，写清入口与活动包的版本关系。新增活动包时，将两个 ZIP 和校验资料单独作为 Release 附件，核对下载结果和授权范围。原有标签和附件保持不变。

普通作品修改无需阅读本目录或更新版本号。
