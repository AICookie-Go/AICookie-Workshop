# 活动现场的备用安装包

默认从[启动指引](../START.md)开始。网络正常时，WorkBuddy 先取得对应系统的启动脚本，脚本自动下载并验证完整活动包。**只有网络不稳、GitHub 不通或想提前分发时，才需要组织者备包。** WorkBuddy 对话仍需网络。

## 收到 ZIP 后

在 WorkBuddy 打开一个独立的本地活动文件夹，例如 `AICookieLab`。使用短英文路径，不含空格，建议预留 3.5 GiB。请把同一行的两个文件及下方通用试玩包放在这个文件夹里，保留文件名，无需手动解压。

| 电脑 | 启动脚本 | 完整活动包 |
| --- | --- | --- |
| Apple 芯片 Mac | [start.sh](../start.sh) | [AICookie-Workshop-v0.2.0-macos-arm64.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/AICookie-Workshop-v0.2.0-macos-arm64.zip) |
| Windows x64 | [start.ps1](../start.ps1) | [AICookie-Workshop-v0.2.0-windows-x64.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/AICookie-Workshop-v0.2.0-windows-x64.zip) |

**两个系统还需同一份 [AICookie-Preview-v0.5.0-release.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.5.0/AICookie-Preview-v0.5.0-release.zip)**，保留在入口脚本旁，勿解压。 如果还要离线生成 M1 V1.1 应用，再把 [AICookie-M1-v0.6.0.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.6.0/AICookie-M1-v0.6.0.zip) 原名放到启动脚本旁。两个系统共用这一份 M1 构建包。v0.3.0 至 v0.5.0 用户按 [START.md](../START.md#已有-v030-活动文件夹) 另存新版入口，后文命令使用 `start-060.sh` 或 `start-060.ps1`，只需复用已有环境，保留原脚本与作品。

请助手对照[脚本摘要和命令](../START.md#给助手的执行步骤)检查文件。安装程序优先读取旁边的 ZIP，在 SHA-256 通过后解压，保留预放的文件。在线下载的基础包解压后清理，试玩 ZIP 保留供复核。工具位于 `.aicookie/`，作品位于 `AICookie-Workshop/ideas/`。后续打开最外层，直接说要改哪件作品。

## 现场手动检查

在活动文件夹运行。首次 `setup` 包含编译验证，`doctor` 复查已有环境，第三条在浏览器打开秒表。

**Mac（Apple 芯片）**

```bash
bash start.sh setup
bash start.sh doctor
bash start.sh run workbuddy.py examples/original/stopwatch.c
```

**Windows x64（PowerShell）**

```powershell
& .\start.ps1 setup
& .\start.ps1 doctor
& .\start.ps1 run workbuddy.py examples/original/stopwatch.c
```

按 A 开始，再按 A 暂停，按 B 清零。S3 验证程序只用于检查编译，浏览器试玩也不会生成掌机应用。

### 现场需要应用 BIN 时

先按[设备选择表](../M1-BUILD.md#核对设备)核对硬件，以下为 1.2.1 IPS 的示例。旧作可用[离线增量包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)，按[升级指引](../M1-BUILD.md#放入原活动目录)操作。在同一活动目录选一条运行。可把 `examples/original/stopwatch.c` 换成自己的 `ideas/foo.c`。

| 系统 | 用原版秒表验证出包 |
| --- | --- |
| Apple 芯片 Mac | `bash start.sh bin examples/original/stopwatch.c --hardware m1-121-ips` |
| Windows x64 PowerShell | `& .\start.ps1 bin examples/original/stopwatch.c --hardware m1-121-ips` |

首次 `bin` 优先读同层的 `AICookie-M1-v0.6.0.zip`。缺少时会从[工作坊 v0.6.0 Release](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)下载，校验后安装到 `AICookie-Workshop/m1-v0.6.0/`。以后可以离线复用。构建成功后，核对 `builds/` 下本次独立目录里的 `stopwatch-m1-121-ips.bin` 和 `build-report.json`。只生成 M1 V1.1 独立应用，无需接掌机。Windows 原生和真机效果尚待验证。

| 遇到的情况 | 怎样继续 |
| --- | --- |
| 摘要错误、下载中断或平台不符 | 停止运行并核对文件名、系统、脚本和压缩包。重新领取有问题的文件，保留原工程 |
| 试玩正常但无法生成 BIN | 保留原作，核对启动脚本是否 v0.6.0，M1 构建包是否同名且校验通过。请勿用 S3 验证程序或上次产物代替 |
| 已有同名工程 | 保留它。此前直接解压 v0.2.0 的工程可用[原版说明](https://github.com/AICookie-Go/AICookie-Workshop/blob/v0.2.0/docs/offline.md)继续，迁移前先[备份作品](development/project-handoff.md) |
| S3 通过，电脑试玩失败 | 参考[电脑试玩检查](development/engineering/host-setup.md)，仅修复有问题的部分 |
| 暂时无法使用 WorkBuddy | 已装好后，可按上表在本机试玩可信示例 |
| 看不到以前的作品 | 先检查打开的是否为原活动文件夹。新 ZIP 不含个人作品 |

## 组织者怎么取包

1. 从[公开 Release 的 Assets](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0)下载对应 ZIP 和 [SHA256SUMS.txt](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/SHA256SUMS.txt)。GitHub 的 Source code、Code → Download ZIP 和源码归档均不含编译环境。
2. 从 [START.md](../START.md) 的固定版本链接下载原始脚本，另取上方通用试玩包，核对摘要。不要把 GitHub 展示页面保存为脚本。
3. 如有出包环节，还要从[工作坊 v0.6.0 发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)领取上述 M1 构建包。保留附件原名，不要把它解压进活动包。
4. 使用与参与者相同的平台试装并试玩秒表。有出包环节时，按上表验证首次离线构建和再次复用。Windows x64 仍需原生彩排。不要分发自己的工作目录、账号、令牌或个人作品。
