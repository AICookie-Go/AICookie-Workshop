# 活动现场的备用安装包

默认从[启动指引](../START.md)开始。网络正常时，WorkBuddy 先取得对应系统的启动脚本，脚本自动下载并验证完整活动包。**只有网络不稳、GitHub 不通或想提前分发时，才需要组织者备包。** WorkBuddy 对话仍需网络。

## 收到 ZIP 后

在 WorkBuddy 打开一个独立的本地活动文件夹，例如 `AICookieLab`。使用短英文路径，不含空格，建议预留 3.5 GiB。请把同一行的两个文件放在这个文件夹里，保留文件名，无需手动解压。

| 电脑 | 启动脚本 | 完整活动包 |
| --- | --- | --- |
| Apple 芯片 Mac | [start.sh](../start.sh) | [AICookie-Workshop-v0.2.0-macos-arm64.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/AICookie-Workshop-v0.2.0-macos-arm64.zip) |
| Windows x64 | [start.ps1](../start.ps1) | [AICookie-Workshop-v0.2.0-windows-x64.zip](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/AICookie-Workshop-v0.2.0-windows-x64.zip) |

请助手对照[脚本摘要和命令](../START.md#给助手的执行步骤)检查文件。安装程序优先读取旁边的 ZIP，在 SHA-256 通过后解压，保留预放的文件。在线下载产生的临时 ZIP 在解压后自动清理。工具位于 `.aicookie/`，作品位于 `AICookie-Workshop/ideas/`。后续打开最外层，直接说要改哪件作品。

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

按 A 开始，再按 A 暂停，按 B 清零。S3 验证程序只用于检查编译，正式的 [M1 SDK](../sdk/m1/README.md) 和固件预览资源单独准备。

| 遇到的情况 | 怎样继续 |
| --- | --- |
| 摘要错误、下载中断或平台不符 | 停止运行并核对文件名、系统、脚本和压缩包。重新领取有问题的文件，保留原工程 |
| 已有同名工程 | 保留它。此前直接解压 v0.2.0 的工程可用[原版说明](https://github.com/AICookie-Go/AICookie-Workshop/blob/v0.2.0/docs/offline.md)继续，迁移前先[备份作品](development/project-handoff.md) |
| S3 通过，电脑试玩失败 | 参考[电脑试玩检查](development/engineering/host-setup.md)，仅修复有问题的部分 |
| 暂时无法使用 WorkBuddy | 已装好后，可按上表在本机试玩可信示例 |
| 看不到以前的作品 | 先检查打开的是否为原活动文件夹。新 ZIP 不含个人作品 |

## 组织者怎么取包

1. 从[公开 Release 的 Assets](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0)下载对应 ZIP 和 [SHA256SUMS.txt](https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/SHA256SUMS.txt)。GitHub 的 Source code、Code → Download ZIP 和源码归档均不含编译环境。
2. 从 [START.md](../START.md) 的固定版本链接下载原始脚本，核对两类文件的摘要。不要把 GitHub 展示页面保存为脚本。
3. 使用与参与者相同的平台试装一次并验证秒表。Windows x64 仍需原生彩排。不要分发自己的工作目录、账号、令牌或个人作品。
