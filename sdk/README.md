# M1 创作者套件

以下示例以已核对的 1.2.1 IPS 为准，其他组合先查[设备选择表](../M1-BUILD.md#核对设备)。活动现场按 [START.md](../START.md) 准备 [S3 Lite 精简环境](lite/README.md)。电脑试玩使用 v0.2.0 活动包。[生成 M1 V1.1 应用](../WORKBUDDY.md#满意后再考虑掌机)时，从最外层活动目录运行 `bash start.sh bin ideas/foo.c --hardware m1-121-ips` 或 `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips`，用实际作品名替换 `foo.c`。

首次 `bin` 优先取活动根目录的 `AICookie-M1-v0.6.0.zip`，缺少时从[本仓发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载。校验后安装到 `AICookie-Workshop/m1-v0.6.0/`，以后可离线复用。套件含 [M1 Game SDK v0.2.0 联调版](m1/README.md)。固件预览所需的面板与浏览器运行时须另备，缺少这些资源仍可出包。

下表供使用新版完整源码的维护者检查。请勿从旧活动包内部直接调用这些命令。

| 目标 | 仓库内位置 | 预检方式 |
| --- | --- | --- |
| 构建 M1 应用 | [m1/](m1/README.md) | `python3 tools/m1_play/flow.py doctor --target build --hardware m1-121-ips` |
| 预览已有 BIN | [preview/](preview/README.md) | `python3 tools/m1_play/flow.py doctor --target preview` |

默认使用仓库内套件。构建只查 SDK 与 ESP-IDF，预览已有 BIN 只查面板和运行时。当前工具从根目录练习配置读取 IDF 6.0.1，正式目标还需核对 SDK 指定版本。见[固件环境](../docs/development/engineering/environment-setup.md)与[预览已有 BIN](../docs/development/engineering/simulator-testing.md#预览已有-bin)。

维护者引入套件时应提供版本、支持的板型、验证过的依赖、来源、授权范围与校验清单。在干净目录解压 Git 归档检查两项目标，确认源码、锁文件、面板静态文件和运行时没有被忽略。

**交付边界**　只提交有权分发的最小文件集。设备备份、生产密钥、序列号、用户凭据、个人工作目录和安装缓存均不入仓。通过预检后仍需实际构建、加载和逐项验证，见 [M1 工程指南](../tools/m1_play/README.md)。
