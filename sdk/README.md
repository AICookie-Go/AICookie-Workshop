# M1 创作者套件

活动现场请先安装 [S3 Lite 精简环境](lite/README.md)。它包含编译工具与电脑试玩环境。

这里是随仓库与离线 ZIP 交付的固定位置。**本版提供接入规范和检查工具，正式 SDK、面板及浏览器运行时待提供。** 不要从其他作品拼装驱动。源码试玩不受影响。

| 目标 | 仓库内位置 | 预检方式 |
| --- | --- | --- |
| 构建 M1 应用 | [m1/](m1/README.md) | `python3 tools/m1_play/flow.py doctor --target build` |
| 预览已有 BIN | [preview/](preview/README.md) | `python3 tools/m1_play/flow.py doctor --target preview` |

默认使用仓库内套件。构建只查 SDK 与 ESP-IDF，预览已有 BIN 只查面板和运行时。当前工具从根目录练习配置读取 IDF 6.0.1，正式目标还需核对 SDK 指定版本。见[固件环境](../docs/development/engineering/environment-setup.md)与[预览已有 BIN](../docs/development/engineering/simulator-testing.md#预览已有-bin)。

维护者引入套件时应提供版本、支持的板型、验证过的依赖、来源、授权范围与校验清单。在干净目录解压 Git 归档检查两项目标，确认源码、锁文件、面板静态文件和运行时没有被忽略。

**交付边界**　只提交有权分发的最小文件集。设备备份、生产密钥、序列号、用户凭据、个人工作目录和安装缓存均不入仓。通过预检后仍需实际构建、加载和逐项验证，见 [M1 工程指南](../tools/m1_play/README.md)。
