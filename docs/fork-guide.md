# 做自己的作品或改进仓库

**来参加工作坊**　在 WorkBuddy 打开一个空白的短英文路径文件夹，发给助手[公开仓库链接](https://github.com/AICookie-Go/AICookie-Workshop)，让它先读根目录 [START.md](../START.md)。无需 Fork、Git 或 GitHub 账号。助手只把本机对应的 `start.sh` 或 `start.ps1` 保存到活动目录，按 START.md 核对脚本摘要后，再运行 `bash start.sh setup` 或 Windows x64 PowerShell 的 `& .\start.ps1 setup`。

脚本优先使用旁边预放的同名完整 ZIP，否则匿名下载 [v0.2.0 平台包](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.2.0)，校验后解压到 `AICookie-Workshop/`。运行环境保存在同层 `.aicookie/`，作品和用例保存在 `AICookie-Workshop/ideas/`。续改时打开原活动目录。换电脑或换版本先[单独备份](development/project-handoff.md#备份作品)。

**维护工程**　只在代码工作区维护仓库，保留参与者的活动目录。先核对 `origin` 是否指向 [AICookie-Go/AICookie-Workshop](https://github.com/AICookie-Go/AICookie-Workshop)，查看当前分支和未提交改动。无需新增远端。需要新分支时，在干净的工作目录内运行下例，按实际工作替换分支名。

```sh
git status --short --branch
git remote get-url origin
git fetch origin main
git switch -c feature/my-change origin/main
```

按[贡献指南](../.github/CONTRIBUTING.md)检查拟提交内容。仅在获得相应授权后提交或发起 PR。不要把个人作品、凭据、工具缓存和分发用的大文件提交到源码仓。完整活动包单独经[公开 Releases](https://github.com/AICookie-Go/AICookie-Workshop/releases)分发。后续升级请看[同步说明](development/ci/CI-sync-main.md)。
