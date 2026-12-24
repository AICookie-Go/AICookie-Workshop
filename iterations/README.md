# 从这里接手创作者仓库

**工作坊入口 [v0.3.0](v0.3.0.md)**　·　[配套活动包 v0.2.0](v0.2.0.md)　·　[长期目标与仓库分工](GOAL.md)　·　[版本计划](PLAN.md)　·　[工作记录](WORKLOG.md)　·　[回到创作](../README.md)

给后续维护者和 AI 助手。换会话或上下文压缩后，从本页恢复。只创作个人作品时，直接按[创作入口](../README.md#我从哪里开始)继续。

## 当前接力

| 项目 | 本次交接 |
| --- | --- |
| 目前做到哪里 | [v0.3.0](v0.3.0.md) 调整首次进入工作坊的步骤，配套的[活动包仍用 v0.2.0](v0.2.0.md)。原标签与 ZIP 保持不变 |
| 唯一在推进的目标 | [从空文件夹进入工作坊](PLAN.md#工作坊入口) · 在 WorkBuddy 中打开英文短路径的空白文件夹，发仓库链接和引导词，由助手准备对应系统的活动包。关联 R05、R06、R08、R17、S01、S08 |
| 下一步 | 按[入口指南](../START.md)分别在 Apple 芯片 Mac 和 Windows x64 检查脚本获取、活动包下载或本地复用、摘要校验与首次启动。记录入口版本、所用 ZIP 摘要及访问条件 |
| 怎么算通过 | 在同一个活动根目录内完成首次准备，到浏览器试按键，再次打开后可从原作品继续。分别核对 S3 最小程序编译、本机 C11 检查和浏览器响应，注明是否用了真实 WorkBuddy 会话 |
| 阻塞与可继续项 | 仓库已公开。Mac 匿名获取完整 ZIP、校验和复用已通过。Windows 原生和真实 WorkBuddy 对话仍待检查。可预放同版完整 ZIP |
| 本轮不做 | 不更改 v0.2.0 活动包、覆盖旧作或操作设备。单作品迁移保留在后续计划中 |

## 换会话怎样恢复

1. **先看实际版本。** 在本地运行 `git status --short --branch`、`git log -3 --oneline --decorate`。仓库入口读 [VERSION](VERSION)。另记活动包内的 `AICookie-Workshop/iterations/VERSION` 和 ZIP 摘要。旧标签里的接力表只描述当时状态。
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
| [v0.3.0](v0.3.0.md) · 2026-12-24 | 先打开空白活动目录，WorkBuddy 按平台取包、校验并在原目录续改 | [入口说明](../START.md) · [目标源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.3.0) · [配套活动包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) |
| [v0.2.0](v0.2.0.md) · 2026-12-24 | S3 Lite 现场准备、电脑试玩检查和分系统活动包 | [Release 附件](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) · [源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.2.0) |
| [v0.1.1](v0.1.1.md) · 2026-12-24 | 长期建设方向、版本顺序、任务中断恢复与记录检查 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.1) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.1.zip) |
| [v0.1.0](v0.1.0.md) · 2026-12-24 | 按任务开始创作、检查本机环境、分开构建与预览、保留交接信息 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.0) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.0.zip) |
| [编号前的记录](../docs/CHANGELOG.md#创作者仓库首轮迭代) | 最初导入、单文件工作台、示例与行为回放 | [基线 71262a7](https://github.com/AICookie-Go/AICookie-Demoday/tree/71262a7066558f1f670c82a0bdf32a9ba0cfa472) |

## 查看和切换版本

- 入口版本查仓库 [VERSION](VERSION)。在活动根目录执行 `bash start.sh run tools/creator.py version` 或 `& .\start.ps1 run tools/creator.py version` 查询的是解压后的工具链版本。v0.3.0 入口配套的工具链预期显示 0.2.0。
- 要复现问题，另记 `git rev-parse HEAD`、本地改动或 ZIP 摘要。`main` 会继续前进，活动和复测请用指定标签。
- 升级或回到旧版时，先[备份个人作品](../docs/development/project-handoff.md)，在新文件夹解压目标版本，复制一份作品验证。保留原目录。仓库 ZIP 不含你的 `ideas/`。

## 维护者怎样发布下一版

1. 从[计划](PLAN.md)选择一个用户目标，先复现，记录它关联的 R 或 S 编号。保留其他任务的原编号和验证结果。
2. 在独立分支改动。兼容修复递增末位，增加能力递增中位，破坏兼容性时先提供迁移说明。版本号采用 `主版本.次版本.修订号`。
3. 更新 `VERSION`，按[模板](TEMPLATE.md)新增单独的 `vX.Y.Z.md`。同步本页、[工作记录](WORKLOG.md)、首页、[变更索引](../docs/CHANGELOG.md)和计划。新版本留新记录，旧版本按标签查原文。
4. 执行[仓库回归](../docs/development/ci/CI-validation.md)。只更新入口时锁定配套 ZIP 的版本和 SHA-256，复测在线取包与本地复用。更新二进制资源时再为两个平台制作新版活动包，分系统验证。
5. 经授权同步主分支和对应标签，写清入口与活动包的版本关系。新增活动包时，将两个 ZIP 和校验资料单独作为 Release 附件，核对下载结果和授权范围。原有标签和附件保持不变。

普通作品修改无需阅读本目录或更新版本号。
