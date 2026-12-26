# M1 构建工具

[模块版本 v0.3.0](VERSION) · [组合记录](../../iterations/MODULES.md) · [单文件入口](open/README.md) · [板级 SDK](../../sdk/m1/README.md)

按[设备选择表](../../M1-BUILD.md#核对设备)核对主板引脚、Launcher、屏和分区。下例仅用于 1.2.1 IPS。

在 WorkBuddy 活动文件夹里，请直接按 [START.md](../../START.md) 用 `bash start.sh bin ideas/my-game.c --hardware m1-121-ips` 或 `& .\start.ps1 bin ideas/my-game.c --hardware m1-121-ips`，自动使用本地精简环境。下方源码命令供维护者使用。

默认支持 WLX-TMDCJ-M1 V1.1。使用 ESP-IDF 6.0.1 和随仓 Game SDK 编译独立应用，不需要设备或面板。V1.0 不能混用。

创作者从下表选择一项即可。原工具的参数、颜色与工程机验收说明供维护者按需查阅。仅在电脑上试玩时使用[现有作品](../../examples/README.md)或[本地工作台](../../WORKBUDDY.md)，无需进行固件操作。

| 目前的目标 | 对应操作 |
| --- | --- |
| 首次准备、换机或环境有误 | [固件环境准备](../../docs/development/engineering/environment-setup.md) · 检查构建 SDK 与 IDF |
| 选定源码，准备出包 | [构建与测试](../../docs/development/engineering/build-and-test.md#生成独立应用) · 不依赖预览工具 |
| 手上已有应用 BIN | [固件预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin) · 只需面板和运行时 |

## 上机前核对

- `flow.py` 对外接历史套件及待预览镜像使用的检查上限是 `0x260000`（2,490,368 字节）。[平台说明](../../docs/platform/内容包格式与上架.md)中的四槽方案预算为 2,400,000 字节。槽位能容纳文件不代表符合发布预算。随仓 V1.1 联调版的构建上限取更小的 2,400,000 字节，并核对编译后的分区表摘要。交付前要核对实际 SDK、分区表、Launcher 和平台的全部约束。
- 逐项验证按键映射、首启确认、正常退出并返回 Launcher、异常恢复。当前 [M1 适配器](open/game0_main.c)及第四槽临时测试都不能证明这些条件已满足。未核验前只保留候选。

## 按目标准备环境

单文件出包依赖已随仓提供，固件预览工具另行提供。维护者明确需要同时诊断两组依赖时使用 `python3 tools/m1_play/flow.py doctor --hardware m1-121-ips`。若只为完成一次出包或一次预览，按下方对应目标分开检查。检查缺项返回 2，请看各项的 `status`、`detail` 和 `next`。

## 三种用法

### 只生成 BIN

在仓库根目录执行。输出的项目目录含 `build-report.json`，其中 `file` 指向生成的独立应用。

```sh
python3 tools/m1_play/flow.py doctor --target build --hardware m1-121-ips
python3 tools/m1_play/flow.py build --source examples/original/stopwatch.c --hardware m1-121-ips
```

首次检查使用 `python3 tools/m1_play/flow.py doctor --target build --hardware m1-121-ips`。已有环境直接[生成应用并核对报告](../../docs/development/engineering/build-and-test.md#生成独立应用)。

### 预览已有 BIN

首次检查使用 `python3 tools/m1_play/flow.py doctor --target preview`。按[已有镜像预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin)运行，不需要源码和构建 SDK。

### 构建并预览

按[组合任务](../../docs/development/engineering/build-and-test.md#生成独立应用)出包后启动面板。默认工程放在用户目录 `.aicookie/plays/` 下。每次生成独立目录，保持原 SDK 和作品不变。预览失败时先保留原应用。

命令 `bash tools/m1_play/create.sh --source "$PWD/ideas/light-box.c" --hardware m1-121-ips` 仍为组合任务。可在 `--source` 前加 `--build-only`。只有指定原双轨飞行示例时才用 `bash tools/m1_play/create.sh "COOKIE DODGE" "0011011010100101"`，需提供外部配套完整版 SDK，另需原工程的 profile、启动、电池、配置、存储、IMU 和日志接口。

<details>
<summary>维护者调试时如何覆盖位置</summary>

优先级为显式参数、当前进程的环境变量、仓库内默认路径。仅对已知可信的兼容安装使用覆盖。环境变量需绝对路径，错误覆盖不会自动退回其他版本。

| 参数 | 可选环境变量 | 默认位置 |
| --- | --- | --- |
| `--kit` | `M1_KIT` | `sdk/m1/` |
| `--panel` | `M1_PANEL` | `sdk/preview/panel/s3_simulator.py` |
| `--runtime` | `M1_RUNTIME` | `sdk/preview/emu/` |

`M1_OUTPUT` 可选仓库外输出父目录，`M1_PREVIEW_PORT` 可选预览端口。脚本兼容 `M1_REUSE_TAB=1`，此时不自动开页。端口变更后以实际输出地址为准。

</details>

## 颜色约定

画布使用 RGB565 数值，JD9853 SPI 发送高字节在前。整屏和局部共用 play_pack_rgb565_be，模拟器选择 --lcd-endian be。红、绿、蓝的线上字节分别为 F8 00、07 E0、00 1F。顶部三条应从左到右为红绿蓝。Starter 的 LVGL 已启用 LV_COLOR_16_SWAP，不重复转换。旧版低字节先发项目保留 --lcd-endian le。

## 确认后临时验收

随仓 V1.1 联调版禁用旧 `confirm` 临时写机流程。以下仅适用于外接历史套件与配备本地夹具的 M1 工程机。请保持供电和数据线连接。普通 Starter 合并镜像不可用于此流程。M1_PORT 指定串口，M1_FIXTURE 指向该设备预先核验的私有参考目录，含 partition-table.bin、otadata.bin、game_3-backup.bin 和已验证的第四槽临时启动记录 temporary-otadata.bin。缺少或不匹配就停止。不要从其他机器复制这些文件。

用户明确同意当前镜像后，使用预览返回的工程目录和完整哈希。哈希用于确认版本一致，用户授权由交互层负责。

```sh
python3 tools/m1_play/flow.py "$PROJECT" confirm --approved-sha256 "$APPROVED_SHA"
```

再次构建后哈希必须相同。先回读与比对，再临时写入第四槽和启动记录。飞行示例使用 USB 传输关卡。独立源码不读取飞行关卡，音频由平台初始化。独立玩法按各自规则检查输入、反馈和重开，当前只报告恢复状态，不自动给出性能合格结论。飞行示例观察工程内 private/play.log，至少连续 30 个完整窗口、A 和 B 各按 5 次。最长采集 160 秒，可在采样完成后创建 private/stop 文件提前结束。正常退出和串口程序报错均会尝试恢复并逐字节核对。断电、强杀进程或拔线可能中断恢复。保留 private 下的原始备份，交由设备维护人员核对，未见 RESTORED_VERIFIED 不得视为成功。每个输出目录只用于一次硬件测试。

## 飞行示例性能回归

```sh
bash tools/validate.sh --static
python3 tools/m1_play/performance.py "$PROJECT/private/play.log"
```

静态测试使用构造样本与模拟串口故障，不访问掌机。真机检查平均动画刷新 58–62 FPS、最大帧间隔和所有有效按键响应均不超过 20 ms，PCM 每秒 490–510 个 48 样本块，无写入错误或超过 8 ms 的写间隔。异常、重启、样本不足或缺失配对窗口均不通过。按键终点是局部 SPI 传输返回，未测光学或声学延迟。音色、响度、画面仍需人工确认。

参考基线为 Pulse Drop 修正版，107 个窗口，6456 次刷新，约 60.01 FPS，最大间隔 18.790 ms，25 次实体按键最大 4.063 ms，53796 个 PCM 块。仅用于历史对照。Cookie Dodge 已验证模拟器编译、按键和计分，尚无独立真机结果。
