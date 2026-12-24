# 手动同步工作坊私仓

参与者使用[组织方提供的活动包](../../offline.md)。续改时直接打开原工程，无需 Git 同步。换版本前单独备份 `ideas/`、素材和用例，把新包解压到另一个目录。

本页只供已有权限的维护者使用。先保存所有修改，核对 `origin` 指向 [AICookie-Go/AICookie-Workshop](https://github.com/AICookie-Go/AICookie-Workshop)。如果目标有误或工作区尚有改动，先查明情况，勿覆盖已有文件。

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

无法快进时先在独立分支保留自己的版本，再检查差异并人工处理。不要强制重置。引入其他仓库的改进时，单独检查来源、授权、依赖和测试。同步源码不会取得[活动 ZIP 内的工具资源](../../offline.md#组织者怎么取包)。
