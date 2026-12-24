# 做自己的作品或改进仓库

**来参加工作坊**　向组织者领取[自己电脑对应的活动 ZIP](offline.md#收到-zip-后)，解压后按[首页](../README.md#复制给-ai)开始。无需 Fork、Git 或 GitHub 权限。个人作品保存在 `ideas/`，换电脑或换版本先[单独备份](development/project-handoff.md#备份作品)。

**维护工程**　仅在已有授权的私有仓库工作目录操作。先核对 `origin` 是否指向 [AICookie-Go/AICookie-Workshop](https://github.com/AICookie-Go/AICookie-Workshop)，查看当前分支和未提交改动。无需新增远端。需要新分支时，在干净的工作目录内运行下例，按实际工作替换分支名。

```sh
git status --short --branch
git remote get-url origin
git fetch origin main
git switch -c feature/my-change origin/main
```

按[贡献指南](../.github/CONTRIBUTING.md)检查拟提交内容，仅在获授权后向私仓提交或发起 PR。保留个人作品、凭据、私有工具缓存和分发用的大文件在源码仓之外。现场活动包单独经[私有 Releases](offline.md#组织者怎么取包)分发。后续升级请看[同步说明](development/ci/CI-sync-main.md)。
