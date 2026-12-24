# 手动同步工作坊仓库

<a id="手动同步工作坊私仓"></a>

**参与者无需 Git 同步。** 首次在 WorkBuddy 打开空白活动文件夹，发[仓库链接](https://github.com/AICookie-Go/AICookie-Workshop)，让助手先读 [START.md](../../../START.md)。启动脚本可匿名取得 v0.2.0 完整活动包，也可使用与脚本同层的同名 ZIP。续改时重开原活动目录并沿用 `start.sh` 或 `start.ps1`。环境在 `.aicookie/`，换版本前单独备份 `AICookie-Workshop/ideas/`、素材和用例。

**以下只适用于维护者的 Git 工作区。** 先保存所有修改，核对 `origin` 指向 [AICookie-Go/AICookie-Workshop](https://github.com/AICookie-Go/AICookie-Workshop)。如果目标有误或工作区尚有改动，先查明情况，勿覆盖已有文件。

```sh
git status --short --branch
git remote get-url origin
git fetch origin main
git log --oneline --left-right main...origin/main
```

确认需要同步本地 `main` 且可快进时再执行。

```sh
git switch main
git merge --ff-only origin/main
```

无法快进时先在独立分支保留自己的版本，再检查差异并人工处理。不要强制重置。引入其他仓库的改进时，单独检查来源、授权、依赖和测试。同步源码不会取得[完整活动 ZIP 内的工具资源](../../offline.md)。
