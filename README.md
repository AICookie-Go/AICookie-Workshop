<h1 align="center">AICookie 创作机 · 线下工作坊</h1>

> **已做好的玩法要用在 1.2.1 IPS 上？** 在原活动目录[把这段话发给 WorkBuddy](M1-BUILD.md#给原开发助手的提示词)。保持原玩法，重新生成与屏幕匹配的应用。1.2.0 有 TN 和 IPS 两种，先查[硬件组合](M1-BUILD.md#核对设备)。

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

1. **新建一个活动文件夹。** 在 WorkBuddy 里打开本地空文件夹，例如 `AICookieLab`。选一个英文短路径，避免中文和空格。
2. **[复制一句话给 WorkBuddy](#复制给-ai)。** 助手会按电脑系统取得精简包，在这个文件夹里安装，验证编译和试玩工具。首次需联网，现场可用[预先准备的完整 ZIP](docs/offline.md)。
3. **说说你的创意。** 作品存在 `AICookie-Workshop/ideas/`，环境存在旁边的 `.aicookie/`。以后打开同一个活动文件夹，可以改原作或创作第二个游戏。
4. **想带到掌机上时**，告诉助手“请先核对我的主板、Launcher、屏幕和分区，再把刚才的作品生成 M1 应用 BIN，告诉我文件在哪里”。[生成应用](#从电脑到掌机)只在电脑上完成，不上传、不刷机。

[启动指引](START.md) · [活动包下载](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0) · [WorkBuddy 教程](WORKBUDDY.md)

## 我从哪里开始

| 我想…… | 从这里开始 |
| --- | --- |
| 现场首次准备，或遇到工具缺失 | [启动指引](START.md) · [首次准备电脑](WORKBUDDY.md#第一次准备电脑) |
| 在电脑上试玩一个已有作品 | [挑选示例](examples/README.md) · [电脑试玩环境](docs/development/engineering/host-setup.md) |
| 用 AI 做个新游戏或工具 | [复制创作指令](#复制给-ai) · [新手教程](WORKBUDDY.md) · [AI 开发指南](docs/development/ai-guide.md) |
| 继续修改，或换一个助手 | [修改原作](WORKBUDDY.md#如何改第二版) · [交给另一个助手](WORKBUDDY.md#换一个-ai-继续改) · [备份与换电脑](docs/development/project-handoff.md) |
| 加图片、中文、交互或联网能力 | [素材与字体](assets/README.md) · [接口支持范围](docs/sdk.md) · [硬件资料](docs/hardware-design/README.md) |
| 把作品生成 M1 V1.1 应用 BIN | [一句话出包](WORKBUDDY.md#满意后再考虑掌机) · [环境准备](docs/development/engineering/environment-setup.md) · [构建与测试](docs/development/engineering/build-and-test.md) |
| 直接预览手里的 BIN | [固件预览](docs/development/engineering/simulator-testing.md#预览已有-bin) · [预览套件](sdk/preview/README.md) |
| 在自己的掌机上使用，或分享作品 | [安装与发布条件](docs/platform/README.md) · [真机验收](docs/development/release/交付与验收.md) |
| 扩展原生工程或贡献经验 | [架构](docs/architecture.md) · [组件](components/README.md) · [贡献指南](.github/CONTRIBUTING.md) |

> [工作坊入口 v0.6.0](iterations/v0.6.0.md) 沿用 [v0.2.0 活动包](iterations/v0.2.0.md)，电脑试玩模块为 v0.5.0。首次生成 BIN 时再取 M1 v0.6.0 套件。已用 [v0.5.0](iterations/v0.5.0.md)、[v0.4.0](iterations/v0.4.0.md) 或 [v0.3.0](iterations/v0.3.0.md) 的作者，请保留原文件夹，按 [START.md](START.md#已有-v030-活动文件夹) 另存新版入口。Windows x64 原生运行和 M1 V1.1 真机效果待验证。

## 复制给 AI

在 WorkBuddy 里打开本地活动文件夹，把下面整段发给它。

```text
请按 https://github.com/AICookie-Go/AICookie-Workshop 的 START.md，在当前活动文件夹里完成首次准备。识别本机系统和芯片，下载并校验对应的启动脚本和精简包，安装到这个文件夹。分别确认 ESP32-S3 编译、电脑 C11 和试玩扩展 0.5.0 是否通过。都通过后问我想做什么游戏。以后都在这里创作，保留已有作品，不改全局设置，不上传、不刷机。
```

**可以从这句话开始**　“做一个心算十秒的小游戏。按 A 开始默数，再按 A 停下，告诉我比 10 秒快了还是慢了。按 B 重来。”

**试过以后接着说**　“保留原来的按键，帮我记下这次打开以来最准的一次成绩。”

个人作品保存在 `AICookie-Workshop/ideas/`，默认不进 Git。换电脑前请[单独备份](docs/development/project-handoff.md#备份作品)。电脑试玩会执行本机 C 程序，只运行可信源码。活动包和联网要求见[现场说明](docs/offline.md)。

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

完成首次准备后，在最外层活动目录选择自己系统的两条命令。

**Mac（Apple 芯片）**

```bash
bash start.sh run tools/creator.py doctor
bash start.sh run workbuddy.py examples/original/stopwatch.c
```

**Windows x64（PowerShell）**

```powershell
& .\start.ps1 run tools/creator.py doctor
& .\start.ps1 run workbuddy.py examples/original/stopwatch.c
```

第一条检查电脑能否编译和运行作品，通过后再用第二条打开浏览器。按 A 开始计时，再按一次暂停，按 B 清零。

</details>

## 硬件与开发能力

M1 面向 ESP32-S3，320 × 240 横屏，使用方向键和实体按键。硬件操作需核对[实际板型与按键映射](docs/hardware-design/README.md)。

- **快速创作**　[单文件接口](tools/m1_play/open/play.h)提供时间、按键、绘制、ASCII 文字和短音。
- **复杂工具**　先查[能力清单](docs/sdk.md)。图片、中文字形、存储和语音等需要对应资源或额外适配。
- **原生开发**　可以使用[工程组件](components/README.md)和第三方 SDK。单文件创作的限制仅适用于快速接口。

## 从电脑到掌机

以下仅示范已核对的 1.2.1 IPS，其他屏或版本按[设备选择表](M1-BUILD.md#核对设备)替换 `--hardware`。先在原活动文件夹告诉助手想打包哪一件作品。比如“请用心算十秒的原源码，为 1.2.1 IPS 生成 M1 应用，只交付 BIN 和构建报告。”助手会在最外层调用启动脚本，无需换仓库或自行配置驱动。已有 v0.3.0 至 v0.5.0 工程请将下表的脚本名换成按上文另存的 `start-060.sh` 或 `start-060.ps1`。

| 在活动目录执行 | 自己的作品，按实际文件名替换 | 原版秒表 |
| --- | --- | --- |
| Mac（Apple 芯片） | `bash start.sh bin ideas/foo.c --hardware m1-121-ips` | `bash start.sh bin examples/original/stopwatch.c --hardware m1-121-ips` |
| Windows x64（PowerShell） | `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips` | `& .\start.ps1 bin examples/original/stopwatch.c --hardware m1-121-ips` |

首次 `bin` 优先使用启动脚本旁的 `AICookie-M1-v0.6.0.zip`，没有时从[本仓库 v0.6.0 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载。校验后安装到 `AICookie-Workshop/m1-v0.6.0/`，以后可离线复用。构建成功后打开 `builds/` 下本次新建的目录，找到 `foo-m1-121-ips.bin` 或 `stopwatch-m1-121-ips.bin` 及 `build-report.json`。

| 目标 | 这一步能拿到什么 |
| --- | --- |
| 先在电脑上试 | 作品源码和浏览器试玩页。实际按键后再确认手感 |
| 生成 M1 V1.1 应用 | 供 Launcher 用户槽使用的独立应用 BIN 和[构建报告](docs/development/engineering/build-and-test.md#核对本次结果) |
| 预览已有 BIN | 配套面板与运行时就绪后，核对加载的镜像和交互。无需重新编译 |
| 安装与分享 | [私有推送、安装验收、公开发布](docs/platform/上传审核与下发.md)分别确认。公开作品与公开源码也分开决定 |

仅适配 **M1 V1.1**。请勿用于 V1.0 或整机烧录。根目录 LVGL 练习镜像、S3 环境测试程序均不能安装到 M1。电脑上构建成功后，掌机按键、显示、声音和返回 Launcher 仍待实机确认。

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
