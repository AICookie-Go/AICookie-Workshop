# 按能力找示例

每个例子是一个独立的 C 文件，复用同一份 [play.h](../tools/m1_play/open/play.h)。新建作品时只参考需要的逻辑，保留当前工程的硬件初始化和作者已有的设计。想做专注钟可以先看秒表，想做带光标的工具可以先看画板。

| 想复用的能力 | 示例和代码位置 | 最小验证 |
| --- | --- | --- |
| 电脑端联网、小存档 | [双城天气](original/connected.c) 按[扩展说明](../WORKSHOP-PREVIEW.md)创建，同步复制[用例](original/connected.test.json) | 左右换城市，A 读取，B 强刷，重启核对城市，断网核对旧值和无记录状态 |
| 工具、计时、暂停恢复 | [秒表](original/stopwatch.c) 的 `advance` 独立处理时间差，`draw_dial` 分区更新 | A 启动，运行时 B 不清零。A 暂停后再按 A 续计，暂停时 B 清零。[用例](original/stopwatch.test.json) |
| 按键边沿、状态切换 | [点灯](original/glow.c) 的 `cross` 与 `play_tick` 用 9 位记录灯光，单次按下计一步 | A、上、左、A、下、下、右、右、A 后胜利，共 03 步。B 重置。[用例](original/glow.test.json) |
| 绘图、颜色和局部刷新 | [画板](original/ink.c) 的 `tile` 画 6×6 色块，只提交变化区域 | 右移一格，A 换色，B 清空后回到中心。[用例](original/ink.test.json) |
| 连续移动、碰撞、计分与结算 | [接星星](original/falling_star.c) 的 `play_tick` 按经过时间累计位移，`reset_game` 重置状态 | 左右键移动，接住一颗加一分，漏三颗结束，A 重开。[用例](original/falling_star.test.json) |

## 看一份示例

从仓库根目录执行。Windows 将 `python3` 换成 `py -3`。本机需要 Python 3.9+、C11 编译器，打开工作台还需要浏览器。只运行已审查的可信源码。两个命令可独立使用。

```sh
python3 tools/creator.py test examples/original/stopwatch.c
python3 workbuddy.py examples/original/stopwatch.c
```

第一条检查[本机行为](../docs/development/behavior-tests.md)，第二条打开浏览器。其他作品将文件名替换为 `glow.c`、`ink.c` 或 `falling_star.c`。

## 从示例改编

指定改编时用 `python3 tools/creator.py new my-watch --from-example stopwatch`。这只复制源码。按新需求另写 `ideas/my-watch.test.json`，保留原例。普通新作从[空骨架](../templates/original/play.c)开始，已有作品按[备份与续改](../docs/development/project-handoff.md)处理。

需要存档、网络、语音、AI 或传感器时，先看[能力和待接入项](../docs/sdk.md)。新增示例应包含源码、实际依赖、可复用部分、最小操作和预期结果。只有样例数据时说明数据来源，不能据此宣称设备或云服务已接通。
