# 从这里接手创作者仓库

**线下工作坊 [v0.2.0](v0.2.0.md)**　·　[长期目标与仓库分工](GOAL.md)　·　[版本计划](PLAN.md)　·　[工作记录](WORKLOG.md)　·　[回到创作](../README.md)

给后续维护者和 AI 助手。换会话或上下文压缩后，从本页恢复。只创作个人作品时，直接按[创作入口](../README.md#我从哪里开始)继续。

## 当前接力

| 项目 | 本次交接 |
| --- | --- |
| 目前做到哪里 | v0.2.0 是 Workshop 线下首版，沿用 Demoday v0.1.1 的创作与交接流程。两个系统的活动 ZIP 分别交付，范围和验收见[本版记录](v0.2.0.md) |
| 唯一在推进的目标 | [第一次参加线下工作坊](PLAN.md#线下工作坊首版) · 让参与者从活动 ZIP 进入 WorkBuddy，完成编译环境检查，在电脑上试玩。关联 R05、R06、R08、R17、S01、S08 |
| 下一步 | 按[取包说明](../docs/offline.md#组织者怎么取包)核对活动 ZIP 和摘要。Mac 的两项环境检查与浏览器秒表已复核。优先在 Windows x64 和未装开发工具的 Mac 解压至新目录，按[首页指令](../README.md#复制给-ai)观察首次准备和秒表试玩 |
| 怎么算通过 | 分平台记录 S3 最小程序编译、本机 C11 编译链接运行和浏览器按键结果。重复启动可复用已有环境，个人作品保持完好。单独注明是否用真实 WorkBuddy 会话 |
| 阻塞与可继续项 | 缺活动资源时换取同版完整 ZIP。主机 C 编译器缺失时只补对应工具。正式 M1 SDK 和固件预览套件仍待提供，不影响独立检查 S3 环境和主机试玩 |
| 本轮不做 | 不覆盖旧作品，不用 S3 探针或练习镜像安装到 M1。个人作品留在本地，不自动上传、发布或刷机 |

## 换会话怎样恢复

1. **先看实际版本。** 在本地运行 `git status --short --branch`、`git log -3 --oneline --decorate`。离线包读 [VERSION](VERSION) 并记录包摘要。旧标签里的接力表只描述当时状态。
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

工具链、作品、M1 SDK 和 Launcher 各自记版本。v0.1.x 归档在 Demoday，v0.2.0 起由 Workshop 私仓维护线下包。组织者以私有 Release 的实际附件为准。源码 ZIP 不含活动所需的二进制资源。

| 版本 | 改了什么 | 取得同一版 |
| --- | --- | --- |
| [v0.2.0](v0.2.0.md) · 2026-12-24 | S3 Lite 现场准备、电脑试玩检查和分系统活动包 | [私有 Release 附件](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) · [源码标签](https://github.com/AICookie-Go/AICookie-Workshop/tree/v0.2.0) |
| [v0.1.1](v0.1.1.md) · 2026-12-24 | 长期建设方向、版本顺序、任务中断恢复与记录检查 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.1) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.1.zip) |
| [v0.1.0](v0.1.0.md) · 2026-12-24 | 按任务开始创作、检查本机环境、分开构建与预览、保留交接信息 | [源码](https://github.com/AICookie-Go/AICookie-Demoday/tree/v0.1.0) · [ZIP](https://github.com/AICookie-Go/AICookie-Demoday/archive/refs/tags/v0.1.0.zip) |
| [编号前的记录](../docs/CHANGELOG.md#创作者仓库首轮迭代) | 最初导入、单文件工作台、示例与行为回放 | [基线 71262a7](https://github.com/AICookie-Go/AICookie-Demoday/tree/71262a7066558f1f670c82a0bdf32a9ba0cfa472) |

## 查看和切换版本

- 读 [VERSION](VERSION)，或运行 `python3 tools/creator.py version`。Windows 可用 `py -3`。没有 Git 和编译器也能查版本。
- 要复现问题，另记 `git rev-parse HEAD`、本地改动或 ZIP 摘要。`main` 会继续前进，活动和复测请用指定标签。
- 升级或回到旧版时，先[备份个人作品](../docs/development/project-handoff.md)，在新文件夹解压目标版本，复制一份作品验证。保留原目录。仓库 ZIP 不含你的 `ideas/`。

## 维护者怎样发布下一版

1. 从[计划](PLAN.md)选择一个用户目标，先复现，记录它关联的 R 或 S 编号。保留其他任务的原编号和验证结果。
2. 在独立分支改动。兼容修复递增末位，增加能力递增中位，破坏兼容性时先提供迁移说明。版本号采用 `主版本.次版本.修订号`。
3. 更新 `VERSION`，按[模板](TEMPLATE.md)新增单独的 `vX.Y.Z.md`。同步本页、[工作记录](WORKLOG.md)、首页、[变更索引](../docs/CHANGELOG.md)和计划。新版本留新记录，旧版本按标签查原文。
4. 执行[仓库回归](../docs/development/ci/CI-validation.md)，用同一提交制作两个包含对应系统二进制资源的活动 ZIP。分别核对 SHA-256，解压到新目录，复测目标场景及相邻路径。列出实测、未测和遗留问题。
5. 经授权将同一提交同步到 Workshop 私仓主分支和同名 Git 标签。在私有 Release 的 Assets 中单独附上两个活动 ZIP 和校验资料。核对下载结果与原包一致。已发布标签保持不动。发现问题发布修订版。

普通作品修改无需阅读本目录或更新版本号。
