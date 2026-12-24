# 自动构建与交付

线下仓 v0.2.0 保留两份工作流模板，尚未启用 GitHub Actions。当前仓库凭据未获工作流写入权限。首次活动按[本地复现](CI-validation.md)和[分平台安装](../../offline.md)验收。后续由有权限的维护者核对运行额度和触发条件，再决定是否启用。模板若启用，将在推送到 `main` 或 `feature/**`、提交 PR 或手动触发时运行。

| 任务 | 做什么 | 产物 |
| --- | --- | --- |
| [static-checks](../../../.github/workflow-templates/static-checks.yml) | 主机测试、原工作台回归、归档后解压，编译新作品骨架和目录内的全部样例 | main 非 PR 运行保存仅含 Git 跟踪文件的源码 ZIP 和摘要 14 天 |
| [build-firmware](../../../.github/workflow-templates/build-firmware.yml) | 在 ESP-IDF 6.0.1 容器编译根目录默认工程，再新建计数器，分别核验练习镜像 | 两份 JSON 报告，保留 7 天 |

**现场分发**　组织者从[私有 Releases 领取对应系统的活动 ZIP](../../offline.md#组织者怎么取包)。仓库源码、GitHub 自动生成的源码压缩包和 static-checks 的归档都缺少 S3 Lite 大文件，不用作现场安装包。发放前需按实际平台解压验证。

练习任务只验证仓库中的练习工程。没有把作者电脑中的个人源码上传到 GitHub，也不产生掌机安装包。正式独立应用候选需要匹配的 [M1 工程](../../../tools/m1_play/README.md)，首启、退出和真机体验都要另行验证。

[本地复现](CI-validation.md) · [人工同步](CI-sync-main.md)
