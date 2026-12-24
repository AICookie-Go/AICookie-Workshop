# M1 Game SDK

[模块版本](VERSION) · [兼容信息](kit.json) · [仓库版本组合](../../iterations/MODULES.md) · [应用构建工具](../../tools/m1_play/README.md)

**v0.1.0 联调版**。目标为 WLX-TMDCJ-M1 **V1.1**、ESP32-S3、ESP-IDF 6.0.1，参考 Launcher 1.1.0。不要混用 V1.0 的背光、电源和按键定义。板型来自套件声明，工具不会连接掌机识别实际型号。

## 先验证一次出包

在完整仓库根目录运行。Windows 可用 `py -3`。已有作品只需将最后一条命令的路径替换为实际的自包含 C 文件。

```sh
python3 tools/creator.py version
python3 tools/m1_play/flow.py doctor --target build
python3 tools/m1_play/flow.py build --source examples/original/stopwatch.c
```

输出中的 `file` 指向 `game0/build/authored_play.bin`，项目根目录有 `build-report.json`。这是用户槽的应用候选。**不要向 0x0 或 factory 写入，不执行 ESP-IDF 日志末尾的默认烧录命令。** 构建、固件预览、真机安装、公开发布分别验收。

- 若显示 `kit: MISSING`，先确认本地版本及是否解压完整。旧副本另存，按[升级说明](../../docs/development/engineering/environment-setup.md#旧版工程如何升级)迁移作品。
- 若检查结果来自 `env`，旧的 `M1_KIT` 覆盖了仓内默认套件。在命令后加 `--kit sdk/m1` 显式选择此套件。仅在需要外部驱动时指定其他兼容目录。
- 若显示 `idf: UNAVAILABLE`，按[环境指南](../../docs/development/engineering/environment-setup.md)复用已有安装或补齐工具。只做源码试玩可跳过本页。
- 如果只缺固件预览资源，保留已生成的 BIN 和报告。源码 ZIP 可用于备份，无法替代应用镜像。

## SDK 是必需的吗

使用本仓的单文件出包流程时，构建工具会把作品、[适配入口](../../tools/m1_play/open/README.md)、[运行模块](../../main/play_runtime/README.md)和下列组件一起编译。创作者只需使用 [play.h](../../tools/m1_play/open/play.h)。这套接口不需要单独安装到掌机。

| 目录或文件 | 用途 |
| --- | --- |
| [game_sdk](game_sdk/README.md) | 板级 LCD、局部刷新、输入、电池与系统启动标记 |
| [audio](audio/README.md) | ES8311 输出和功放控制，使用 ESP-IDF 原生接口 |
| [game0](game0/README.md) | 最小工程配置，入口与构建文件由工具生成 |
| [partitions.csv](partitions.csv) | 对照 Launcher 现有四槽布局，构建时比对参考分区表摘要 |

**原生工程可以替换板级组件。** 替换后需自行满足同一板型的引脚、内存与显示输入约定，匹配四槽布局、应用上限、首帧确认、失败回退和返回 Launcher。也要同步改适配器、构建依赖和测试。仅替换文件夹名称不能保证兼容。当前没有验证任意自定义 SDK、第三方云端接收规则或不同板号的兼容性。

## v0.1.0 的适用范围

来自现有 M1 玩法工程及 V1.1 适配，按单文件联调提取。板级驱动、音频与配置随本 SDK 同步升级。只保留启动记录所需的受限接口，未引入出厂信息写入、通用 EEPROM 读写、个人存档、联网或私有应用素材。

按 2,400,000 字节保守检查应用大小。每个物理槽为 0x2F0000 字节，平台实际发布限额需另核。旧版双轨飞行的扩展依赖另由配套的完整工程提供。量产 BSP 参数、实屏、按键、声音、双键返回、重新进入和异常恢复仍需匹配实机验收。
