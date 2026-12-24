# M1 应用工程默认配置

跟随 [Game SDK 版本](../VERSION)。本目录提供 [sdkconfig.defaults](sdkconfig.defaults)，[生成器](../../../tools/m1_play/flow.py)在仓库外创建独立的 `game0` 工程，复制配置、作品、入口和组件。无需在这里运行 idf.py。

配置面向 ESP32-S3、16 MiB DIO Flash、八线 PSRAM 和 [四槽分区](../partitions.csv)，启用应用回退及可复现构建选项。工程目录名不决定安装槽位。变更时同步 [kit.json](../kit.json) 和匹配的板型与 Launcher 验收记录，并从干净目录重建验证。不要提交本机 sdkconfig、缓存或编译产物。
