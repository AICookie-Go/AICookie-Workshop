---
name: play-build
description: 从指定作品源码生成 M1 独立应用 BIN，或按明确请求验证根目录练习固件。仅试玩、续改、诊断环境或预览现有 BIN 时跳过。
---

# 构建与交付

## 先判断有没有必要构建

- **现场首次准备或验证 S3 Lite**　按[环境技能](../play-setup/SKILL.md#现场准备)执行。最小程序验证通过也不交付 M1 BIN。
- **已有 BIN，只想预览**　直接按[固件预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin)核对已有镜像，无需作品源码。
- **已有作品，只想在电脑上看效果**　用[现场入口](../../WORKBUDDY.md#自己跑一遍)运行可信的原文件，不创建新作品。
- **只要求准备或检查**　按[环境技能](../play-setup/SKILL.md)中匹配的一行执行后结束。

## 从源码生成 M1 应用

1. 先按[硬件选择表](../../M1-BUILD.md#核对设备)核对引脚、屏幕、Launcher 与布局。1.2.0 有 TN 和 IPS 两种，未知时停止出包。下表示例仅适用 1.2.1 IPS。如是旧作，先备份、复核原作摘要。只在作者明确要求时为 **M1 V1.1** 生成应用。确认是使用 [play.h](../../tools/m1_play/open/play.h) 的自包含 C 源文件。原双轨飞行工程、额外资源或其他板型另行核对。勿以示例替代指定作品。核对源码、版本与现有改动，保留原文件。
2. 留在最外层活动目录。若为 v0.5.0 或更早的入口，按 [START.md](../../START.md#已有-v030-活动文件夹) 另存新版入口并校验。下表中的脚本名相应换成 `start-060.sh` 或 `start-060.ps1`。已装好的 v0.2.0 活动包和 `.aicookie/` 可继续复用，不要求另开仓库或重新安装。只在首次准备或报错时查[环境指南](../../docs/development/engineering/environment-setup.md)。
3. 先在电脑上对可信源码做同名测试或链接检查。按系统选择一条 `bin` 命令。参数相对 `AICookie-Workshop/`，实际文件名替换 `foo.c`。不要调用活动包内旧版 `flow.py` 代替入口。

| 系统 | 生成指定作品 | 作者明确要求用秒表检查时 |
| --- | --- | --- |
| Apple 芯片 Mac | `bash start.sh bin ideas/foo.c --hardware m1-121-ips` | `bash start.sh bin examples/original/stopwatch.c --hardware m1-121-ips` |
| Windows x64 PowerShell | `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips` | `& .\start.ps1 bin examples/original/stopwatch.c --hardware m1-121-ips` |

首次 `bin` 先找活动根目录里的 `AICookie-M1-v0.6.0.zip`，否则从[工作坊 v0.6.0 Release](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载。校验后安装在 `AICookie-Workshop/m1-v0.6.0/`，后续离线复用。校验或下载失败时，按[备用包指引](../../docs/offline.md)恢复，不清理作品或其他版本。

## 核对与交付

- [核对本次结果](../../docs/development/engineering/build-and-test.md#核对本次结果)。只认 `builds/` 下本次独立目录中的 `<作品名>-<硬件编号>.bin` 和 `build-report.json`，核对源文件摘要、hardware、panel、layout、lcd_init_sha256、板型、大小、BIN 摘要和模块版本。失败时报告首个有效错误及保留的文件，不交付旧包。
- 编译失败先看本次 `build.log` 的第一条 `play.c` 报错，只移植屏驱时保留原作并报告。若已获授权修复源码，另存副本后再出包。若 `snprintf` 可能截断，按文本最大长度增大显示缓冲区并预留终止符。保留 `-Werror`，只改源文件，不修改临时工程。
- 报告应用与构建报告的实际路径。只出包时到此结束。需要固件预览时另查套件，预览受阻不影响交付已核验的 BIN。Windows 原生执行与掌机首启、画面、音频、操作、退出和重进均独立验收。
- 仅为用户槽生成独立应用。不要写入 `0x0` 或 `factory`，不要执行日志里的烧录提示，不上传、不推送、不发布。

## 仅在明确维护 LVGL 根工程时

依照[根目录练习与仓库检查](../../docs/development/engineering/build-and-test.md#根目录练习与仓库检查)执行匹配目标的命令，保留报告与同版 ELF、MAP。练习镜像不用于 M1。
