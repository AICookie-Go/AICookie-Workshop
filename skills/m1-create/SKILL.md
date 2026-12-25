---
name: m1-create
description: 作者要新建 AICookie 游戏、互动工具或大幅调整交互时使用。小修改只需当前源码和相关接口。
---

# 从一句想法做出可操作的作品

作品需要联网或小存档时，先读[电脑试玩服务](../play-services/SKILL.md)。含服务接口的作品不进入 M1 出包流程。

适用于新作或大改。已有工程沿用当前版本。操作范围遵循[工程规则](../../AGENTS.md)。

现场首次使用时，先按[活动包说明](../../docs/offline.md)核对组织方发放的系统专用 ZIP，再执行[现场准备](../play-setup/SKILL.md#现场准备)。分别确认 S3 最小程序编译和本机 C11 检查的结果后，再问创意。作者已经给过的要求直接沿用。正常续改复用原文件夹和已安装工具，不重跑首次准备。

以下 `run …` 命令在 Apple 芯片 Mac 前加 `bash tools/workshop.sh`，在 Windows x64 PowerShell 前加 `& .\tools\workshop.ps1`。从解压后的活动包根目录运行。

## 先确定第一轮体验

确认开场三秒能看到什么、第一次按键会改变什么、怎样完成或重来。工具类作品先说清输入、结果和撤销方式。作者已有清晰的规则就直接实现，只追问会改变玩法的缺失信息。遇到当前接口无法支持的功能，保留原目标并标明缺口。

## 只改这份作品

1. 首次准备环境、换机器或工具出错时按[环境技能](../play-setup/SKILL.md)检查本机，已有本次结果就复用。需要确认作品名时运行 `run tools/creator.py list`。新作使用 `ideas/<slug>.c`，例如 `ideas/light-box.c`。新建前先检查同名文件，用 `run tools/creator.py new light-box` 创建骨架。继续创作时沿用作者指定的源码，先看当前版本并保留可恢复副本。`ideas/` 默认被 Git 忽略，单看 Git 状态找不到全部作品。
2. 读 [play.h](../../tools/m1_play/open/play.h)，包含 `#include "play.h"`，实现 `play_init` 和 `play_tick`。按需要复用的能力查[示例索引](../../examples/README.md)，只取相关逻辑。保持原例可用，独立设计布局、规则和反馈。
3. 画布为 320×240，原点在左上。初始化时画完整首屏。之后用 `rect`、`text` 绘制，用 `present(x,y,w,h)` 提交合法的变化区域，同时覆盖移动物体的新旧位置。文字限 ASCII，短音用 `tone`。静止时无需反复提交。
4. `play_tick(ms, held, pressed)` 接收启动后的毫秒数与按键掩码。单次动作判断 `pressed & KEY_A`，连续移动判断 `held & KEY_LEFT`。用时间差控制节奏，保留小数位移或使用定点数，避免高刷新率下逐帧取整造成停滞。
5. 回调内不阻塞，不直接操作 GPIO、网络、文件系统或系统命令，不创建后台任务。需要扩展能力时先说明所需的平台接口。

## 试玩与继续修改

`workbuddy.py` 编译并执行本机原生代码，没有隔离沙箱。检查源码及其包含文件，只运行可信内容。优先复用现场 Python 和本机 C 编译器，缺项看 [play-setup](../play-setup/SKILL.md)。

给新作品补一个[最小行为用例](../../docs/development/behavior-tests.md)，覆盖首次输入与预期变化，按需求补暂停、失败或重新开始。当前回放不能表达的行为给出手动验收步骤。按需求验证，禁止为通过测试篡改预期。

以下命令中的文件名按实际作品替换。有同名用例时 `test` 已含编译，无需再跑 `check`。只需编译时用 `check`。

**Mac（Apple 芯片）**

```bash
bash tools/workshop.sh run tools/creator.py test ideas/light-box.c
bash tools/workshop.sh run workbuddy.py ideas/light-box.c
```

**Windows x64（PowerShell）**

```powershell
& .\tools\workshop.ps1 run tools/creator.py test ideas/light-box.c
& .\tools\workshop.ps1 run workbuddy.py ideas/light-box.c
```

保持进程运行，使用终端实际返回的本机地址。修改后只重启自己已核实的预览进程，复用标签页时加 `--no-open`，核对页面已更新。端口被其他工程占用时加 `--port 0`。

按作品目的验证首屏和关键动作，工具类按输入、结果和恢复验证。交付源码路径、源码 SHA-256 前 12 位、按键、实际变化与未测项。无法操控浏览器时只报告已完成的编译或启动，提供终端地址，不把监听端口当试玩通过。默认停在本机，只有作者提出固件需求时才转 [play-build](../play-build/SKILL.md)。
