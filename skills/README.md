# 给 AI 的任务索引

作品需要联网或小存档时，先读[电脑试玩服务](play-services/SKILL.md)。含服务接口的作品不进入 M1 出包流程。

本页供查找专项流程。按当前 [AGENTS.md](../AGENTS.md) 选择与本次任务相关的文件，已有明确路径时直接打开。命令从仓库根目录运行，无需全局安装技能。

## 创作者

| 作者想做什么 | 读取哪个技能 | 本轮交付 |
|---|---|---|
| “做个点灯谜题”“把我的画板改成双人接力” | [m1-create](m1-create/SKILL.md) | 保存在 `ideas/` 的独立 C 源码、操作说明、实际试玩结果 |
| “只调整原来的双轨飞行关卡” | [m1-flight](m1-flight/SKILL.md) | 符合原规则的标题和关卡，具备配套环境时再验证 |
| “本机编译器找不到”“要准备哪套环境” | [play-setup](play-setup/SKILL.md) | 分开说明本机试玩、练习固件、正式 M1 的可用条件 |
| “画面黑屏”“按一次怎么走了两格” | [play-debug](play-debug/SKILL.md) | 复现操作、证据、结论与最小修复建议 |

首次手动操作可查[本机使用指南](../WORKBUDDY.md)。普通续改直接处理已有作品，新建作品或大改交互时使用原创技能。源码试玩无需 ESP-IDF。新想法里出现“飞行”也可以自己写规则，只有明确修改原双轨关卡时才走专用技能。

## 工程与验证

| 任务 | 读取哪个技能 | 边界 |
|---|---|---|
| 修改已有工程、组件或根目录的 LVGL 练习 | [play-develop](play-develop/SKILL.md) | 区分作品逻辑和驱动，保留作者改动 |
| 预览已有 BIN | [固件预览](../docs/development/engineering/simulator-testing.md#预览已有-bin) | 不要求源码、构建 SDK 或 IDF |
| 确认构建目标、打包及校验 | [play-build](play-build/SKILL.md) | 根目录练习产物不能用于 M1 安装 |
| 作者明确要求评估真机效果 | [play-device-test](play-device-test/SKILL.md) | 准备验收用例、核对同版证据，分开记录安装与实际运行 |

## 经验与作品贡献

| 任务 | 读取哪个技能 |
|---|---|
| 整理已发布作品的按键、版本、素材和使用说明 | [plays-archive](plays-archive/SKILL.md) |
| 整理能被其他开发者复现的通用经验 | [experience-pr](experience-pr/SKILL.md) |

贡献任务默认先在本地整理。提交、推送及创建 PR 按作者的明确授权执行。新增技能时，以同名目录保存 `SKILL.md`，在文件开头写明 `name` 与 `description`，并在这里登记适用场景。
