# M1 V1.1 板级主机测试

在仓库根目录运行 `python3 -m unittest discover -s tests -p test_m1_board.py -v`。Windows 可用 `py -3`。沿用创作工具的 C11 编译器选择，优先读取 `CC`，再查找 cc、clang 或 gcc。缺编译器时本组显示跳过。

[测试入口](../test_m1_board.py)在临时目录中直接编译[板级组件](../../sdk/m1/game_sdk/README.md)的两个源文件，使用 [mock](mock/) 提供的最小声明替代硬件调用。

- [按键](test_keys.c) 使用虚拟时间。覆盖数字键与防抖、全部 4096 个 ADC 读数、短按、组合键延迟和长按、采样中断、开机保持与初始化失败。
- [启动标记](test_boot.c) 仅模拟一页内存。检查地址、大小、校验、槽位范围、连续失败计数、清除及 I/O 故障。

测试不访问设备。真实按键电压、掉电期间写入和 Launcher 启动与回退仍需另行验证。
