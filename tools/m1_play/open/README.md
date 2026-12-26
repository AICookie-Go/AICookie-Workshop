# 单文件作品的 M1 V1.1 入口

本入口跟随 [M1 构建工具版本](../VERSION)。[play.h](play.h) 是作品接口，[game0_main.c](game0_main.c) 将它接到 [Game SDK](../../../sdk/m1/README.md)。仅适用 WLX-TMDCJ-M1 V1.1。编译时的引脚检查无法识别实际掌机板号，V1.0 不能混用。

## 从同一份源码出包

先按[设备选择表](../../../M1-BUILD.md#核对设备)核实硬件，以下示例只适用于 1.2.1 IPS。在仓库根目录运行以下命令。第一条在电脑上回放秒表用例，第二条需要 ESP-IDF 6.0.1，生成独立应用 BIN。

```sh
python3 tools/creator.py test examples/original/stopwatch.c
python3 tools/m1_play/flow.py build --source examples/original/stopwatch.c --hardware m1-121-ips
```

换成自己的作品时，把第二条命令中的文件换成实际路径。只修改作品的 `play_init()`、`play_tick()` 及相关业务代码。生成的工程是副本，构建报告和后续验证见[构建与测试](../../../docs/development/engineering/build-and-test.md)。联调包不含 Launcher，不能当作整机镜像写入。

## 设备行为

- `play_init()` 负责绘制首帧。入口提交全屏、打开显示并启动按键扫描后才调用启动确认。后续在 `play_tick()` 内用 `present()` 提交变化区域。颜色用 `RGB()`，无需自行交换字节。
- 方向键对应 `KEY_UP`、`KEY_DOWN`、`KEY_LEFT`、`KEY_RIGHT`。A、B 对应 F4、F3。X、Y 对应 F1、F2，分别映射到 `KEY_MENU`、`KEY_HOME`。两键共用 ADC，单按会等待约 120 毫秒判定组合键。
- 按键任务独立采样。每帧的 `held` 是最近一次按住状态，`pressed` 汇总自上一帧以来的新按键，同一键在两帧间多次按下只报告一次。用 `ms` 计算时间，避免在作品回调内等待按键或长时间阻塞。
- 同时按住 X 和 Y 满 1.5 秒，主循环在下一次读取按键时停止作品，关闭声音并发起返回 Launcher。电源键不交给作品。这个入口只访问启动标记，不代作品读写存档。

主机回放可检查作品逻辑。实屏显示、组合键、声音、启动保护与重新进入需在匹配板型和 Launcher 上单独验收。
