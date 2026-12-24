<h1 align="center">AICookie 创作机 · 线下工作坊</h1>

<p align="center">
  <strong>带上装好 WorkBuddy 的电脑，现场做出第一个能玩的作品。</strong><br>
  游戏、计时器、像素画板，作品保存在你的电脑上。
</p>

<p align="center">
  <a href="#复制给-ai">开始创作</a> ·
  <a href="#我从哪里开始">找到起点</a> ·
  <a href="examples/README.md">试玩示例</a> ·
  <a href="docs/README.md">开发文档</a> ·
  <a href="#仓库建设与版本计划">建设与版本计划</a>
</p>

<p align="center">
  <img src="tools/m1_play/host/m1-front.png" alt="AICookie 创作机示意图，横屏、方向键和实体按键" width="285">
</p>

**会前只需装好 WorkBuddy**，确认能打开并对话。现场从组织者领取[适合你电脑的活动 ZIP](docs/offline.md#收到-zip-后)，完整解压到新文件夹。在 WorkBuddy 里打开同时含有 `README.md`、`workbuddy.py` 和 `tools/` 的那一层。参与者无需访问 GitHub。

组织者请按[取包说明](docs/offline.md#组织者怎么取包)从 [v0.2.0 的 Assets](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) 下载对应系统的活动包和 SHA256SUMS.txt。普通源码 ZIP 缺少 S3 Lite 资源。

1. **先准备电脑。** [复制下面的指令](#复制给-ai)给 WorkBuddy。它会先安装或复用 S3 Lite，用一个小程序验证编译，再单独检查电脑试玩工具。
2. **再说创意。** 等助手报告两个结果，告诉它想做什么、按哪个键、会发生什么。第一次也可以先[试玩秒表](WORKBUDDY.md#自己跑一遍)。
3. **继续改。** 下次打开原文件夹，告诉助手作品名和想改的地方。别用新 ZIP 覆盖这里的 `ideas/`。

## 我从哪里开始

| 我想…… | 从这里开始 |
| --- | --- |
| 现场首次准备，或遇到工具缺失 | [使用活动包](docs/offline.md) · [首次准备电脑](WORKBUDDY.md#第一次准备电脑) |
| 在电脑上试玩一个已有作品 | [挑选示例](examples/README.md) · [电脑试玩环境](docs/development/engineering/host-setup.md) |
| 用 AI 做个新游戏或工具 | [复制创作指令](#复制给-ai) · [新手教程](WORKBUDDY.md) · [AI 开发指南](docs/development/ai-guide.md) |
| 继续修改，或换一个助手 | [修改原作](WORKBUDDY.md#如何改第二版) · [交给另一个助手](WORKBUDDY.md#换一个-ai-继续改) · [备份与换电脑](docs/development/project-handoff.md) |
| 加图片、中文、交互或联网能力 | [素材与字体](assets/README.md) · [接口支持范围](docs/sdk.md) · [硬件资料](docs/hardware-design/README.md) |
| 准备编译环境，生成 M1 应用 BIN | [环境准备](docs/development/engineering/environment-setup.md) · [构建与测试](docs/development/engineering/build-and-test.md) |
| 直接预览手里的 BIN | [固件预览](docs/development/engineering/simulator-testing.md#预览已有-bin) · [预览套件](sdk/preview/README.md) |
| 在自己的掌机上使用，或分享作品 | [安装与发布条件](docs/platform/README.md) · [真机验收](docs/development/release/交付与验收.md) |
| 扩展原生工程或贡献经验 | [架构](docs/architecture.md) · [组件](components/README.md) · [贡献指南](.github/CONTRIBUTING.md) |

> **活动版 [v0.2.0](iterations/v0.2.0.md)** 面向 Apple 芯片 Mac 和 Windows x64。S3 Lite 用来验证 ESP32-S3 编译环境。[活动 ZIP](docs/offline.md) 也已带上电脑试玩用的 C 编译器。[正式 M1 板级 SDK 和固件预览套件](sdk/README.md)尚未随包提供。

## 复制给 AI

打开解压后的活动文件夹，把下面这段发给 WorkBuddy。首次准备时无需手动敲命令。

```text
请读这个文件夹里的 AGENTS.md 和 create/index.md，按线下工作坊流程开始。
先在本机安装或复用 S3 Lite，编译验证，再单独检查电脑试玩工具。请分别告诉我结果。
准备好再问我想做什么，收到创意后把作品保存在 ideas/，在这台电脑打开试玩。
保留已有作品和修改。只在本地操作，不上传、不发布、不刷机。
```

**可以从这句话开始**　“做一个心算十秒的小游戏。按 A 开始默数，再按 A 停下，告诉我比 10 秒快了还是慢了。按 B 重来。”

**试过以后接着说**　“保留原来的按键，帮我记下这次打开以来最准的一次成绩。”

个人作品保存在 `ideas/`，默认不进 Git。换电脑前请[单独备份](docs/development/project-handoff.md#备份作品)。电脑试玩会执行本机 C 程序，只运行可信源码。活动包和联网要求见[现场说明](docs/offline.md)。

## 从示例里找灵感

| 作品 | 可以试什么 | 可以复用的部分 |
| --- | --- | --- |
| [接星星](examples/original/falling_star.c) | 左右接星，漏三颗后按 A 重开 | 移动、碰撞、计分与结算 |
| [秒表](examples/original/stopwatch.c) | A 启停，暂停时 B 清零 | 时间差、暂停恢复、局部绘制 |
| [点灯](examples/original/glow.c) | 方向键选位置，A 翻转，B 重置 | 单次按键、棋盘状态、胜利判断 |
| [画板](examples/original/ink.c) | 移动光标，A 换色，B 清空 | 色块、光标和局部刷新 |

[查看每个示例的按键用例和运行方法](examples/README.md)。想改编时，请助手把示例另存成自己的作品，保留原例。

<details>
<summary>手动试玩秒表</summary>

完成首次准备后，在工程根目录选择自己系统的两条命令。

**Mac（Apple 芯片）**

```bash
bash tools/workshop.sh run tools/creator.py doctor
bash tools/workshop.sh run workbuddy.py examples/original/stopwatch.c
```

**Windows x64（PowerShell）**

```powershell
& .\tools\workshop.ps1 run tools/creator.py doctor
& .\tools\workshop.ps1 run workbuddy.py examples/original/stopwatch.c
```

第一条检查电脑能否编译和运行作品，通过后再用第二条打开浏览器。按 A 开始计时，再按一次暂停，按 B 清零。

</details>

## 硬件与开发能力

M1 面向 ESP32-S3，320 × 240 横屏，使用方向键和实体按键。硬件操作需核对[实际板型与按键映射](docs/hardware-design/README.md)。

- **快速创作**　[单文件接口](tools/m1_play/open/play.h)提供时间、按键、绘制、ASCII 文字和短音。
- **复杂工具**　先查[能力清单](docs/sdk.md)。图片、中文字形、存储和语音等需要对应资源或额外适配。
- **原生开发**　可以使用[工程组件](components/README.md)和第三方 SDK。单文件创作的限制仅适用于快速接口。

## 从电脑到掌机

| 目标 | 这一步能拿到什么 |
| --- | --- |
| 先在电脑上试 | 作品源码和浏览器试玩页。实际按键后再确认手感 |
| 生成正式应用 | 匹配 SDK 就绪后，生成独立应用 BIN 和[构建报告](docs/development/engineering/build-and-test.md#核对本次结果) |
| 预览已有 BIN | 配套面板与运行时就绪后，核对加载的镜像和交互。无需重新编译 |
| 安装与分享 | [私有推送、安装验收、公开发布](docs/platform/上传审核与下发.md)分别确认。公开作品与公开源码也分开决定 |

根目录 LVGL 工程供练习。它的镜像和整机固件都不能替代 M1 Launcher 所需的独立应用。

## 项目结构

<details>
<summary>自己的代码、模板和工具在哪里？</summary>

| 位置 | 用途 |
| --- | --- |
| `ideas/` | 创作后生成的个人源码和测试 |
| [examples/](examples/README.md) · [templates/](templates/README.md) · [assets/](assets/README.md) | 示例、骨架、素材约定 |
| [create/](create/index.md) · [skills/](skills/README.md) | 首次引导与专项任务 |
| [workbuddy.py](workbuddy.py) · [tools/](tools/) · [sdk/](sdk/README.md) | 试玩、检查、构建脚本与套件约定 |
| [components/](components/README.md) · [main/](docs/architecture.md) · [tests/](tests/) | 可复用组件、练习工程、自动测试 |
| [iterations/](iterations/README.md) | 版本记录、迭代计划与复测方法 |

</details>

## 文档索引

[全部文档](docs/README.md) · [AI 规则](AGENTS.md) · [开发指南](docs/development/README.md) · [接口](docs/sdk.md) · [交付与验收](docs/development/release/README.md)

## 仓库建设与版本计划

我们希望作者能从一句想法开始，在电脑上试玩，换一个助手也能接着改，最后把确认过的版本带到掌机。**每次集中改好一条使用路径，保留可复现的旧版本。**

**接手维护时先看[当前接力](iterations/README.md#当前接力)**，再核对工作目录与最近的验证记录。即使没有上次的聊天，也能知道接下来做什么、怎样算完成。做个人作品可以跳过本节。

| 想知道什么 | 从哪里看 |
| --- | --- |
| 为什么这样设计，哪些基础要保留 | [仓库建设目标与分工](iterations/GOAL.md) |
| 先做什么，后做什么，怎么验收 | [版本路线图](iterations/PLAN.md#版本路线图) · [逐项计划](iterations/PLAN.md#逐项维护清单) |
| 上次做到了哪一步，还有什么没验证 | [接力记录](iterations/WORKLOG.md) · [各版改动与下载](iterations/README.md#版本档案) |

## 帮助与贡献

[遇到问题](.github/SUPPORT.md) · [经验库](docs/reference/README.md) · [参与贡献](.github/CONTRIBUTING.md) · [迭代计划](iterations/PLAN.md) · [变更记录](docs/CHANGELOG.md) · [安全反馈](.github/SECURITY.md) · [MIT 许可](LICENSE)
