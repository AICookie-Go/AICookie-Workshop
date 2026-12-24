# AI 开发指南

[工作坊首次准备](../../create/index.md) · [工程规则](../../AGENTS.md) · [WorkBuddy 与本机使用](../../WORKBUDDY.md) · [技能索引](../../skills/README.md)

## 先识别本次的源码和目标

**线下首次开始**　使用组织方[系统专用 ZIP](../offline.md#收到-zip-后)解压出的本地工程，不要求参与者下载私仓。按[现场准备](../../skills/play-setup/SKILL.md#现场准备)执行 `setup`，分别确认最小 S3 程序的编译结果和本机 C11 工具的工作状态。两项通过后再问创意，已有明确想法直接沿用。仅检查或安装时报告后停止，续改直接复用。

活动环境下，本文中的 `run …` 在 Apple 芯片 Mac 前加 `bash tools/workshop.sh`，在 Windows x64 PowerShell 前加 `& .\tools\workshop.ps1`。其他页面中直接调用 `python3` 的创作和试玩命令同样用现场入口的 `run` 执行。

在作者选择的本地目录工作。Git 项目先看 `git status --short --branch`，ZIP 工程直接检查文件。仅在处理作品源码且作品不明确时用 `run tools/creator.py list` 检查 `ideas/`，该目录的作品默认不在 Git 跟踪范围内。已有作品先备份再修改，不覆盖同名文件。只读与当前任务匹配的仓库内技能，无需全局安装。

| 作者的需求 | 源码和接口 | 负责的流程 |
|---|---|---|
| 小改已有作品 | 先读指定源码和最近变化 | 按[本地规则](../../AGENTS.md)验证受影响的行为 |
| 新建作品或大幅调整交互 | `ideas/<slug>.c` 和 [play.h](../../tools/m1_play/open/play.h) | [m1-create](../../skills/m1-create/SKILL.md) |
| 只改已有双轨飞行示例的标题或关卡 | [关卡校验逻辑](../../tools/m1_play/flow.py) | [m1-flight](../../skills/m1-flight/SKILL.md) |
| 维护根目录 LVGL 练习或组件 | [构建入口](../../main/CMakeLists.txt) 和同版头文件 | [play-develop](../../skills/play-develop/SKILL.md) |
| 只准备固件环境 | [环境准备](engineering/environment-setup.md) | [play-setup](../../skills/play-setup/SKILL.md)，报告环境后结束 |
| 构建 M1 独立应用 | 选定源码和[构建与测试](engineering/build-and-test.md) | [play-build](../../skills/play-build/SKILL.md)，缺项再看环境页 |
| 直接预览已有 BIN | 只核对镜像和[预览套件](../../sdk/preview/README.md) | [预览已有 BIN](engineering/simulator-testing.md#预览已有-bin)，无需重建 |

**两种固件不可混用。** 根目录的 LVGL 练习使用 ESP-IDF 6.0.1 和 `bash tools/build_all.sh`。它不会把 `ideas/` 下的源码构建成正式 M1 应用，产物不能安装到正式 M1。

## 创作与试玩时先完成一次有反馈的操作

向作者简要说明首屏、第一次输入、成功或失败的判断、重来方式。已有明确要求时直接实现。游戏要让玩家能看清目标，工具要让使用者能确认结果并撤销或重试。下面是可以直接核对的例子。

| 参考源码 | 操作 | 预期 |
|---|---|---|
| [点灯](../../examples/original/glow.c) | 开局按 A，再依次按上、左、A、下、下、右、右、A | 中心和两个对角翻转，共三次操作，显示 `YOU WIN!`。按 B 重开 |
| [画板](../../examples/original/ink.c) | 向右移动，按 A 后继续移动，再按 B | 留下不同颜色的笔迹，清空后画笔回到中央 |
| [接星星](../../examples/original/falling_star.c) | 左右移动接星，故意漏掉三颗，按 A | 漏星计数达到三次后结算，重开时计数归零 |

## 作品接口

- 使用 `#include "play.h"`。在 `play_init` 初始化全部状态并绘制首屏，在 `play_tick` 更新输入、时间、规则和画面。屏幕为 320×240，左上角是原点。
- `pressed` 表示刚按下，`held` 表示持续按住。均以位掩码判断，使用头文件中定义的常量。位置按毫秒差计算，累积小数或使用定点数。不要假定固定帧率。
- 颜色使用 `RGB` 生成 RGB565。用 `rect` 绘制，`text` 显示 ASCII，`tone` 发出短音。变化后用 `present` 提交屏幕范围内的区域，注意清除旧位置。静止时无需持续绘制。
- 当前单文件接口没有通用网络、麦克风、持久存储或中文字库。需要时列出应增加的接口及真实依赖，不臆造调用，不把作者要求改写成另一种玩法。
- 本地运行的是原生 C 程序。运行前检查来源、源文件和包含文件。回调中不阻塞，不访问系统命令、文件、网络或 GPIO，不创建后台任务。不要把设备数据、凭据或私有 SDK 交给 AI。

## 修改和验收

审查新源码后，先用 `run tools/creator.py check ideas/light-box.c` 做主机检查。再从仓库根目录按[本机指南](../../WORKBUDDY.md)运行 `run workbuddy.py ideas/light-box.c`，示例路径换成当前作品。每次修改后重新编译启动，核对终端返回的地址、首屏和一次有效输入。只停止已核实属于本次任务的进程。无法控制浏览器时，报告编译与启动结果并给出本机地址，交互保留为未验证。

维护 LVGL 练习时，按键回调只派发事件，慢操作由工作任务处理。遵守 UI 锁和线程约束，先停止所有访问页面的任务、定时器和回调，再销毁对象。增加图片、字库、音频或缓存时检查连续内存、字体覆盖和素材授权。硬件行为依据当前目标的配置与实现核对，不能从其他板型推断。

在结果里注明作品路径、源码 SHA-256 前 12 位、按键和实际效果。以下各项分别记录 `PASS`、`FAIL` 或 `NOT RUN`，没有运行时说明原因。

| 项目 | 有效证据 |
|---|---|
| 现场环境 | S3 最小程序编译结果、本机 C11 的编译、链接与运行结果。各自单列，不计作作品测试 |
| [作品行为回放](behavior-tests.md) | 指定源码与用例的摘要、逐帧输入和绘制断言 |
| 本机源码试玩 | 本机程序启动、浏览器实际画面与按键反馈 |
| 主机测试 | 执行的测试、输入与结果。可用 `python3 -m unittest discover -s tools/m1_play` 核对仓库已有用例，新作品需另测 |
| 固件构建 | 目标、工具版本、实际产物类型、大小和摘要 |
| 固件验证 | 运行的具体镜像及实际输入与输出 |
| 设备验收 | 同板同版实测，按[真机验证](../../skills/play-device-test/SKILL.md)记录启动、操作、退出和重进 |

普通创作到本机试玩即可。默认不访问设备、不上传、不推送、不公开发布。新作品需要继续改动时，下一轮沿用同一个源码路径。
