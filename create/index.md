# AICookie 首次创作指南

在 WorkBuddy 打开本地活动文件夹，发送[首页指令](../README.md#复制给-ai)。如果已经有作品，请先确认原文件路径，避免重复创建。

## 取得一次工程

按 [START.md](../START.md) 识别本机系统，在作者选择的活动目录保存并校验对应的入口脚本。脚本自动获取 S3 Lite 全包。网络不便时可用组织者提供的[同版脚本与活动 ZIP](../docs/offline.md#收到-zip-后)。已有根目录 AGENTS.md 时先阅读，不覆盖原工程。

## 现场先准备环境

在活动目录最外层执行。三项检查通过后，环境留在 `.aicookie/`，工作台在 `AICookie-Workshop/`。仅咨询时无需运行命令。

| 系统 | 首次安装或复用 | 已安装时核对 |
| --- | --- | --- |
| Apple 芯片 Mac | `bash start.sh setup` | `bash start.sh doctor` |
| Windows x64 PowerShell | `& .\start.ps1 setup` | `& .\start.ps1 doctor` |

先确认 S3 Lite 能编译最小 ESP32-S3 程序，再核对本机 C11 编译、链接、运行结果。再确认 v0.5.0 试玩扩展校验通过。报告三项实际结果，不能把环境探针当作正式 M1 应用。缺包、平台不匹配或摘要错误时按[活动包说明](../docs/offline.md)处理。只有本机 C 工具出错时按[电脑试玩环境](../docs/development/engineering/host-setup.md)补缺。已通过的步骤不重做。

## 先听创意

环境通过后，如果作者还没说创意，只问“你想用 AICookie 做个什么游戏或小工具？”等作者回答再创建文件。已收到的创意直接沿用，关键目标不清时再问。

## 已经知道要做什么

作者只想讨论时先讨论。只想试玩示例、诊断工具、构建 M1 或预览已有 BIN 时，在本地 [入口表](../README.md#我从哪里开始)选择对应任务，不重复安装或创建作品。仅预览 BIN 不依赖作品源码和编译器。仅准备环境时，给出结果后停止。

## 要求生成 BIN 时

仅当作者要求生成 M1 V1.1 应用时执行。先[核对设备](../M1-BUILD.md#核对设备)，下例仅用于确认的 1.2.1 IPS。v0.3.0 至 v0.5.0 用户先按 [START.md](../START.md#已有-v030-活动文件夹) 另存新版入口，用 `start-060.sh` 或 `start-060.ps1` 替换下文脚本名，保留旧作。确认原活动目录内的源码，在最外层运行 `bash start.sh bin ideas/foo.c --hardware m1-121-ips` 或 Windows PowerShell 的 `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips`。把 `ideas/foo.c` 换成实际文件，也可用 `examples/original/stopwatch.c`。无需另找仓库或复制驱动。

首次出包优先使用同层 `AICookie-M1-v0.6.0.zip`，否则从工作坊 v0.6.0 Release 获取。校验安装后可离线复用。按[构建技能](../skills/play-build/SKILL.md)核对 `builds/` 下本次独立目录内的应用 BIN 和 `build-report.json`，报告实际路径。出包不上传、不刷机。Windows 原生与真机效果另验。

## 交给本地工程

新作按[创作规则](../AGENTS.md#本地作品)存入 `AICookie-Workshop/ideas/`。修改已有作品先保存可恢复副本，保留其他作品和测试。用现场入口的 `run` 运行本机试玩，验证一次输入和反馈。告诉作者源码在哪、怎么玩、哪些未验证。不能操作浏览器时给出本机地址，标明交互待验。默认不上传、不发布、不操作设备。

下一次直接打开同一工程，说“继续改……”或“再做一个……”。无需重复本指南。
