# Workshop 电脑试玩扩展 v0.5.0

首次在短英文路径的活动目录按仓库 START.md 准备。入口自动下载、校验并保留 AICookie-Preview-v0.5.0-release.zip。已有旧入口时将新版脚本另存为 start-060.sh 或 start-060.ps1，执行一次 setup，后续也使用这个文件名。离线包只含入口和试玩扩展，首次离线安装另需对应系统的 v0.2.0 活动包。

## 直接交给 WorkBuddy

> 在当前文件夹按 WORKSHOP-PREVIEW.md 使用 v0.6.0 入口和 v0.5.0 试玩扩展，保留已有作品。先检查环境，首次使用新版时先 setup。查询 capabilities，用 connected 示例新建一份名为 my-weather 的双城天气工具，保留用例，完成回放，再启动电脑试玩并给我实际地址。不要上传或刷机。

## 操作

在活动目录最外层执行。Apple 芯片 Mac 使用下表命令。Windows x64 在 PowerShell 中把每行开头的 `bash start.sh` 换成 `& .\start.ps1`。升级过的目录使用实际新版脚本名。

| 目的 | Mac 命令 |
| --- | --- |
| 已装好，检查并复用 | `bash start.sh doctor` |
| 第一次安装 | `bash start.sh setup` |
| 查询功能，准备试玩扩展 | `bash start.sh run tools/creator.py capabilities` |
| 复制示例和用例，只执行一次 | `bash start.sh run tools/creator.py new my-weather --from-example connected` |
| 本地回放，不访问外网 | `bash start.sh run tools/creator.py test ideas/my-weather.c` |
| 打开试玩 | `bash start.sh run workbuddy.py ideas/my-weather.c` |
| 检查离线和重启恢复 | `bash start.sh run tools/m1_play/check_services.py` |

已有作品直接指定原文件。若默认端口被占用，使用终端实际打印的新地址。左右切换北京和上海，A 读取天气，B 强制刷新。第一次启动不自动发送请求。示例只访问 Open-Meteo 的公开天气地址。LIVE 是新响应，CACHE 是五分钟内的缓存，STALE 表示回退旧值，EMPTY 表示没有可用记录。关闭工作台进程再启动，检查 RESTORED 和上次的城市。回放不验证实时天气、真实页面或存档落盘。

## 创作边界

- 作品在 AICookie-Workshop/ideas/，所有路径参数从 AICookie-Workshop/ 起算。执行能力查询后，查看 preview-v0.5.0-release/skills/play-services/SKILL.md、对应 docs/development/services.md 和 tools/m1_play/open/play_services.h。按需显式引入服务头。只运行可信源码。
- 小存档和缓存默认保存在活动目录的 .aicookie/play-services/ 下，按作品绝对路径分开。改名或换目录会使用新的记录。同时打开同一作品会共享数据，避免并行写入。不要保存凭据或隐私信息。测试使用独立目录，勿清除其他作品的数据。
- 电脑服务作品不支持生成掌机应用。确认设备为 1.2.1 IPS 且入口为 v0.6.0 后，普通 play.h 自包含作品可用 `bash start.sh bin ideas/my-game.c --hardware m1-121-ips`，只在作者需要时执行。返回原入口可继续原有离线作品，保留扩展文件与存档。
