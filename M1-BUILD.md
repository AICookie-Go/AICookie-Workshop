# Workshop · 从原作品生成掌机应用

M1 出包模块 v0.6.0 · 适用已完成 v0.5.0 试玩准备的活动目录。**当前批次为 Launcher 1.2.1、JD9853 IPS、14 项分区。** 板级引脚沿用 WLX-TMDCJ-M1 V1.1。主板迭代批次和固件号不能代替实际的屏幕型号。

## 给原开发助手的提示词

确认目标为 1.2.1 IPS 后，在原活动文件夹把下段发给 WorkBuddy。选中了多个作品时，先写明要升级的文件名。

> 请在原 Workshop 活动目录，用我已开发并试玩的那份 C 源码，为 M1 的 Launcher 1.2.1 和 JD9853 IPS 屏重新生成独立应用。目标是 `m1-121-ips`，主板引脚为 V1.1，14 项分区。只更新构建所用的屏驱和分区配置，玩法、画面、按键、音效和个人存档全部保持原样。先找到原作品及其用例、资源，不能确定原作时先向我核对。将它们备份到新的独立目录，记录并核对原源码 SHA-256。不要拿示例、旧 TN 版 BIN 或改名后的文件交付。
>
> 复用已安装的环境，按 https://github.com/AICookie-Go/AICookie-Workshop/blob/v0.6.0/START.md 将对应系统的 v0.6.0 入口另存为 start-060.sh 或 start-060.ps1，核对 SHA-256，已有同版直接复用。保留旧脚本、旧模块和原输出。先用新入口的 run tools/creator.py test 跑原作用例，没有用例就用 check。通过后用同一个入口执行 bin 原作品相对路径 --hardware m1-121-ips。遇到缺包、摘要不符或依赖电脑专用服务时停止出包，告诉我具体原因，不退回旧入口，不擅改源码。
>
> 交付本次新目录中带 m1-121-ips 的 BIN 和 build-report.json 实际路径。复核备份、原作和报告中的源码摘要相同，核对 BIN 的摘要和字节数。检查报告里的 hardware、panel、panel_model、lcd_init_sha256、launcher_reference、layout 和分区表摘要，确认 lcd_verified 为 true。分开说明电脑验证、实际编译和未测的掌机体验。不要上传、推送、安装到掌机或刷机。

## 核对设备

| `--hardware` | Launcher | JD9853 面板 | 分区 |
| --- | --- | --- | --- |
| `m1-121-ips` | 1.2.1 | 2.83″ BOE GV028QVQ-N81 IPS | 14 项 |
| `m1-120-ips` | 1.2.0 | 2.83″ BOE GV028QVQ-N81 IPS | 14 项 |
| `m1-120-tn` | 1.2.0 | 2.8″ IVO C028SN21 TN | 14 项 |
| `m1-110-tn` | 1.1.0 | 2.8″ IVO C028SN21 TN | 10 项 |

同号 1.2.0 曾有两种屏。先查装机记录、面板料号和实际分区。旧 1.1.0 的 14 项变体、V1.0 板或不明组合均不在表内。未确认时保留电脑试玩，先向组织者核对，避免猜测或试刷。14 项版在每个应用槽后划出独立的 100 KiB 存档区。此处只重编译，后续安装或替换时需单独核实存档处理。玩法会重新初始化屏幕，更新 Launcher 后仍需用原作源码重出匹配的 BIN。

## 放入原活动目录

可直接按[新版指引](https://github.com/AICookie-Go/AICookie-Workshop/blob/v0.6.0/START.md#已有-v030-活动文件夹)取得对应系统的启动脚本并校验。首次 `bin` 会自动下载及验证同版 M1 模块。网络受限时，使用[离线增量](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)。

1. 先用发布页的 `SHA256SUMS.txt` 核对 `Workshop-M1-v0.6.0-offline.zip`，再解到空目录。按 `M1-SHA256.txt` 核对内层文件。Mac 可用 `shasum -a 256 -c M1-SHA256.txt`，Windows 可用 `Get-FileHash -Algorithm SHA256 -Path .\start-060.ps1, .\AICookie-M1-v0.6.0.zip` 逐项比对。
2. 把 `start-060.sh` 或 `start-060.ps1`、未经解压的 `AICookie-M1-v0.6.0.zip`、本说明和校验清单放在原活动目录最外层，与 `.aicookie/`、`AICookie-Workshop/`、`AICookie-Preview-v0.5.0-release.zip` 同层。同名文件先比对，内容不同就停下，保留旧文件。
3. 复用原环境。已完成 v0.5.0 试玩准备可直接执行下方命令。未准备时先按 Workshop START.md 完成基础包和试玩环境安装。这个增量包只带出包工具，首次 `bin` 会核验并安装到独立的 `AICookie-Workshop/m1-v0.6.0/`。以后复用该目录。获取或核验失败时停止，保留 v0.4.0 模块与原作品。

## 手动出包

在活动根目录操作。以下用已确认的 1.2.1 IPS 为例，`ideas/foo.c` 换成原作相对于 `AICookie-Workshop/` 的路径。有同名测试时将 `check` 换成 `test`。

**Apple 芯片 Mac**

```bash
bash start-060.sh run tools/creator.py check ideas/foo.c
bash start-060.sh bin ideas/foo.c --hardware m1-121-ips
```

**Windows x64 PowerShell**

```powershell
& .\start-060.ps1 run tools/creator.py check ideas/foo.c
& .\start-060.ps1 bin ideas/foo.c --hardware m1-121-ips
```

确认 `builds/<本次目录>/foo-m1-121-ips.bin` 与同目录的 `build-report.json` 成对保存。当前例子的 `panel` 为 `jd9853-ips`，`layout` 为 `save-100k`，`launcher_reference` 为 `1.2.1`。此例的 `lcd_verified` 应为 `true`，`lcd_init_steps` 为 26，`lcd_init_sha256` 以 `937bf227d2b0` 开头，`partition_sector_sha256` 以 `bb75fa782f88` 开头。其余组合对照[版本清单](https://github.com/AICookie-Go/AICookie-Workshop/blob/v0.6.0/sdk/m1/kit.json)核对完整值，不能只看文件名。报告中 `device` 仍为 `NOT RUN`。现场另验首帧、亮度、灰阶、红绿蓝、方向、按键、声音和 X＋Y 退出后再次进入。Windows 原生环境需单独验证。
