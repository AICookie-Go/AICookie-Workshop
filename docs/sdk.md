# 创作者接口清单

[M1 SDK 交付位置与当前状态](../sdk/README.md) · [按任务选择工程文档](development/engineering/README.md)

## 根据需求选开发方式

| 开发方式 | 已有入口 | 对应边界 |
| --- | --- | --- |
| 快速创作 | [play.h](../tools/m1_play/open/play.h) 和[能力示例](../examples/README.md) | 单文件 C 支持状态、计时、输入、绘制和短音。试玩只需本机工具 |
| 通用应用 SDK | [输入与配网组件](../components/README.md)、[运行模块](../main/play_runtime/README.md) | 目前是可复用的工程模块，还没有统一的应用 SDK。新增能力需明确主机和设备实现 |
| 原生工程 | [ESP-IDF 与 LVGL 工程](development/engineering/README.md)、[M1 适配](../tools/m1_play/README.md) | 可按目标组织多文件、BSP 和第三方组件。自行验证版本、资源占用和授权。根工程产物仅作练习 |

## 快速创作接口

单文件作品实现两个函数，宿主提供四个绘制及声音函数。主机使用 [driver.c](../tools/m1_play/host/driver.c)，M1 侧见 [game0_main.c](../tools/m1_play/open/game0_main.c)。只复用适用接口，保留当前工程的硬件初始化和按键映射。

| 接口 | 约定 | 注意事项 |
| --- | --- | --- |
| `play_init()` | 初始化状态，绘制第一屏 | 重新进入时重置静态状态，宿主会提交首屏 |
| `play_tick(ms, held, pressed)` | 启动后的毫秒数、按住位、新按下位 | 单次动作用 pressed，持续移动用 held。按经过时间推进，保留小数位移 |
| `rect(x,y,w,h,color)` | 左上角为原点的实心矩形 | 屏幕 320 × 240。用 `RGB(r,g,b)` 得到 RGB565，避免自行交换字节 |
| `text(x,y,ascii,fg,bg)` | ASCII 文本，前景色和底色 | 主机单次最多 27 字节，每格约 12 × 16。中文需要另配字形和资源预算 |
| `tone(hz)` | 短音，40–8000 Hz | 声音关闭后也应能理解反馈 |
| `present(x,y,w,h)` | 提交变化区域 | 矩形在屏幕内，覆盖原位置与新位置。静止时不必重复提交 |

按键是位掩码。使用 `pressed & KEY_A`，不要用相等判断组合键。八个逻辑键为 `KEY_A`、`KEY_B`、`KEY_UP`、`KEY_DOWN`、`KEY_LEFT`、`KEY_RIGHT`、`KEY_MENU`、`KEY_HOME`。设备系统保留操作由匹配板型的 SDK 决定。

## 不同层能做什么

先查这项能力在哪一层实现，再决定能否直接写进单文件。下表的主机测试只覆盖列出的行为，掌机结果需另行验证。

| 需求 | 可复用的源码 | 如何验证及限制 |
| --- | --- | --- |
| 计时、暂停、恢复 | [秒表](../examples/original/stopwatch.c)用 `play_tick` 计算时间差 | [秒表用例](../examples/original/stopwatch.test.json)检查暂停与继续，单文件可用 |
| 方向键、绘图、局部刷新 | [画板](../examples/original/ink.c)用 `rect` 和 `present` | [画板用例](../examples/original/ink.test.json)检查移动、换色和回中，清屏效果另看浏览器 |
| 图标、中文字库、长音频 | [素材指南](../assets/README.md)列出转换和资源预算 | 单文件支持基础绘制、ASCII 和短音。解码、字库和音频流须按目标适配 |
| 消抖、连发、双击 | [输入组件](../components/input_abstraction/include/input_abstraction.h)供工程集成 | [状态机测试](../tests/test_input_fsm.c)检查逻辑，物理按键另测 |
| 读取资源、缓存音频 | [运行模块](../main/play_runtime/README.md)提供读取重试与 PCM 队列 | [模块测试](../tests/test_play_runtime.c)检查重试和缓冲。实际存储、录音与播放需要驱动 |
| 蓝牙配网 | [系统组件](../components/ble_provision/include/aic_wifi_prov.h)供工程集成 | 按[配网说明](development/engineering/wifi-provisioning.md)在目标设备核验。单文件尚无通用联网接口 |
| HTTPS GET、小存档 | [电脑试玩扩展](development/services.md)，引入 play_services.h | 限电脑端，M1 暂不支持 |
| 传感器、语音对话、远程 Agent | 单文件暂无对应接口 | 先用标注来源的样例数据验证交互，再分别核验设备、服务和故障恢复 |

[更多示例与按键用例](../examples/README.md) · [如何运行行为测试](development/behavior-tests.md)

## 接入新能力时

先列最小输入和预期反馈，再查[组件入口](../components/README.md)。标明数据来自真实接口、离线样例还是尚未接通的服务。每项新增能力提供头文件、依赖版本、最小示例、资源预算、异常处理和对应测试。多智能体看板先用样例事件测状态变化，语音工具先确认采集、播放、打断、权限和退出释放的实现。工程组件不会随单文件自动链接。

## 需要上机时

[正式适配](../tools/m1_play/README.md)会把选定源码复制为独立工程中的 play.c。校验源文件摘要，再检查目标 SDK、物理按键、显示色序、首次启动确认、退出和重进。当前公开适配器不足以证明这些生命周期要求已在任何特定板型通过。只有在匹配工程与设备上验证完成后，才能给出该版本的设备结论。
