# M1 Game SDK · 按实物选择屏驱

[配置清单](kit.json) · [IPS 屏参](game_sdk/jd9853_ips.h) · [TN 屏参](game_sdk/jd9853_tn.h) · [引脚定义](game_sdk/board_pins.h) · [模块版本](../../iterations/MODULES.md)

**当前目标是 Launcher 1.2.1 + 2.83 英寸 IPS，配置名为 `m1-121-ips`。** 游戏启动时会重新初始化 LCD。即使系统菜单已经显示正常，旧 TN 玩法也要用原源码重新打包。只更新 Launcher 或给旧 BIN 改名都无法切换屏参。

## 选包表

先核对主板引脚版本，再看屏幕物料或同机装配、固件记录，最后确认分区表。下面四项均使用 **WLX-TMDCJ-M1 V1.1** 引脚、ESP32-S3、JD9853 和 320 × 240 横屏。1.2 主板批次沿用这份引脚定义。批次、BSP 版本、Launcher 版本和屏型各自记录。V1.0 的电源、背光和按键定义不同，不支持混用。

| 传给 `--hardware` 的值 | 参考 Launcher | 实物屏与驱动 | 布局 | 适用依据 |
| --- | --- | --- | --- | --- |
| **m1-121-ips** | 1.2.1 | BOE GV028QVQ-N81 · 2.83″ IPS · 26 条 | 14 项 | 12/26 工厂版，当前目标 |
| m1-120-tn | 1.2.0 | IVO C028SN21 · 2.8″ TN · 25 条 | 14 项 | 12/24 工厂版 |
| m1-120-ips | 1.2.0 | BOE GV028QVQ-N81 · 2.83″ IPS · 26 条 | 14 项 | 仅限确认采用相同 IPS 表的变体 |
| m1-110-tn | 1.1.0 | IVO C028SN21 · 2.8″ TN · 25 条 | 10 项 | 仅限原版无独立存档分区的设备 |

同一版本号可能对应不同交付。1.2.0 有 TN 和 IPS 两种记录，1.1.0 另有 14 项布局记录。后者不适用表中 10 项配置。实物不明、版本与屏型冲突、未列出的组合均先核实。工具不连接设备，也不会用当前目标代替选择。屏幕亮暗只能作为排查线索。

## 检查和构建

以下命令用于完整源码仓，Windows 可将 `python3` 换成 `py -3`。Workshop 活动目录请用对应版本的外层入口。示例针对已确认的 1.2.1 IPS，给其他设备打包时要替换目标和实际源码路径。

```sh
python3 tools/m1_play/flow.py hardware
python3 tools/m1_play/flow.py doctor --target build --hardware m1-121-ips
python3 tools/m1_play/flow.py build --hardware m1-121-ips --source examples/original/stopwatch.c
```

- 需要 [Game SDK 0.2.0](VERSION)、[构建工具 0.3.0](../../tools/m1_play/VERSION)、ESP-IDF 6.0.1。旧环境设置了 `M1_KIT` 时在 doctor 和 build 命令后加 `--kit sdk/m1`。只做电脑试玩无需选择屏驱。
- 只想查已有独立应用时，运行 `python3 tools/m1_play/flow.py identify --bin "原应用.bin"`。按已知初始化表完整字节比对。查不到或匹配多套时回原工程核实。命中某表也无法证明实物屏型、分区或实际使用的代码分支。
- 保留每次新工程的 `game0/build/authored_play.bin` 和 `build-report.json`。核对 `source_sha256`、`hardware`、`board`、`panel_model`、`launcher_reference`、`layout`、`lcd_verified`、`partition_sector_sha256` 和 BIN 的 `sha256`。镜像内版本含源码摘要前 12 位和硬件配置名。生成的是用户槽应用，不要执行通用整机烧录或写 factory 的命令。
- [14 项表](partitions.csv)每个 0x2F0000 范围由 0x2D7000 应用和 0x19000 独立存档组成。[10 项旧表](partitions-1.1.csv)整段是应用。两者游戏起点一致，擦写范围不同。构建上限保守取 2,400,000 字节。预留存档区不代表单文件接口实现了存档，不能据此保证替换时保留数据。

## 驱动维护与验收

[板级组件](game_sdk/README.md)和[音频组件](audio/README.md)随应用链接。[默认配置](game0/README.md)仅供生成独立工程。两屏共用 SPI 传输和 RGB565，初始化表独立。面板选择仅作用于生成工程中的 game_sdk 组件，源码和原 SDK 不改写。串口日志中的 JD9853 TN / IPS 表明当前程序的编译选项。

1. 收到新交付时先保留原始包和摘要。分别核对主板批次、BSP 引脚、屏型号、实际编译开关、Launcher 镜像和分区扇区。仅凭版本号或历史注释无法确定兼容性。
2. 只换屏就新增独立参数表和编译选择，换引脚需独立适配器。布局改变要另留 CSV。为已核实的组合新增稳定 ID，保留旧组合。在 [kit.json](kit.json) 登记来源、屏参和分区摘要，更新适配器、模块版本、选包表与 Workshop 打包清单。禁止将已有 ID 改指其他参数。
3. 屏参摘要取目标镜像中连续的初始化步骤，每条 36 字节，依次为命令、32 字节零填充数据、有效长度、小端 16 位延时。分区摘要取用 0xFF 补齐的 4096 字节扇区。对照工厂包，验证每个受影响目标的源码、屏参、布局、BIN 和未登记组合拦截。主机测试另查 SPI 顺序及背光时序。
4. 先用同机匹配的候选验首帧、方向、灰阶与红绿蓝、暗部、边缘、局刷、声音和按键，再同时按住 X+Y 1.5 秒返回，重进并检查异常恢复。记录实物批次、屏型、固件摘要、应用摘要和观察结果。编译和模拟结果不能代替实屏验收。
