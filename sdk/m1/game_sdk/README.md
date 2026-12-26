# M1 V1.1 板级组件 game_sdk

随 [M1 Game SDK](../README.md) 一起版本管理。版本号见 [VERSION](../VERSION)，目标板与配套版本见 [kit.json](../kit.json)。本目录是 ESP-IDF 组件，由生成器通过 `EXTRA_COMPONENT_DIRS` 引入，随作品链接进独立应用 BIN。电脑端源码试玩无需编译这个组件。

**仅供 WLX-TMDCJ-M1 V1.1 联调。** V1.0 与 V1.1 的电源、背光和辅助键接法不同。工具无法从源码推断实物板号，构建通过也不代表真机已验收。

## 创作与接入

单文件作品使用 [play.h](../../../tools/m1_play/open/play.h)，初始化、读键、显示和退出由 [M1 入口](../../../tools/m1_play/open/game0_main.c) 统一处理。在仓库根目录编译一个现有示例即可检查组件是否与作品一起链接。

```sh
python3 tools/m1_play/flow.py build --hardware m1-121-ips --source examples/original/stopwatch.c
```

上例为 1.2.1 IPS。其他目标先查[选包表](../README.md#选包表)。在原生工程中给编译本组件的 CMake 目标定义且只定义一个宏，IPS 用 `AICOOKIE_LCD_JD9853_IPS=1`，TN 用 `AICOOKIE_LCD_JD9853_TN=1`。只给应用 main 定义不会传到独立组件。

开发多文件应用时可参照 [组件依赖](CMakeLists.txt)、[默认配置](../game0/sdkconfig.defaults)和[四槽布局](../partitions.csv)。沿用同一套初始化和返回顺序。应用不改电源自锁、分区布局或其他作品的数据。

| 能力 | 接口与约束 |
| --- | --- |
| 屏幕 | [LCD](launcher_lcd.h) 初始化后再分配[画布](game_display.h)。320 × 240，内存使用原生 RGB565，发送时高字节在前。整屏与局部刷新都经片内 DMA 缓冲分块发送。局刷要求非空且完全在屏幕内，越界不发送。首帧提交成功后再打开显示和背光。 |
| 按键与电池 | 先初始化[电池](launcher_battery.h)，再初始化[按键](game_keys.h)并轮询一次检查 ADC。F4 对应 A，F3 对应 B。F1、F2 共用一个 ADC 通道，同时长按 1.5 秒请求返回 Launcher。单键保留 120 毫秒的组合判定时间。电源键不参与作品输入。 |
| 启动与返回 | [启动管理](launcher_boot.h)配合[启动标记](launcher_eeprom.h)记录连续失败次数，首帧和输入就绪后确认 OTA。退出时清标记、选择原有 Launcher 并复位。只处理固定的 8 字节启动记录，无通用 EEPROM 读写和共享存档提交。 |
| 音频 | 音频在[独立组件](../audio/)中实现，与板层共用 [V1.1 引脚定义](board_pins.h)。 |

## 来源和验证

从 AICookie-Games 的 M1 玩法组件及 V1.1 本地适配版提取。保留 JD9853、按键和电池驱动，增加矩形刷新、RGB565 统一转换及首屏传输错误反馈，收窄启动记录接口。按键阈值沿用 2026 年 12 月的 V1.1 联调实现，仍需与量产 BSP 核对。此版没有提供 IMU、联网、共享存档或旧飞行模板所需的全部扩展接口。

更换板层时，先验证构建、颜色字节序、局部刷新边界及组合键误触，再用匹配板号和 Launcher 验证首帧、声音、长按返回、重新进入和启动失败回退。设备操作单独授权。
