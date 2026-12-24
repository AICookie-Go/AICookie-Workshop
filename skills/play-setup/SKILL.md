---
name: play-setup
description: 线下首次安装或复用 S3 Lite，分别确认最小程序编译和本机 C11 试玩工具。日常续改复用原环境，专项检查只处理对应缺项。
---

# 按任务准备环境

从当前请求和已有文件选**一行**。只读对应教程。目标已经明确就不要再问。先确认本机或远程、系统、架构和当前终端，复用本次检查结果。避免扫描整盘或修改全局配置。

| 当前任务 | 读取与检查 | 什么时候结束 |
| --- | --- | --- |
| 首次参加工作坊、换机或活动包报错 | 先读仓库根目录 [START.md](../../START.md)，再按[现场准备](#现场准备)操作 | 两项通过后回到作者的目标。仅准备工具时报告结果即停 |
| 电脑试玩、主机回放或续改缺工具 | [电脑试玩环境](../../docs/development/engineering/host-setup.md) · Bash 或 PowerShell 入口可在没有 Python 时启动 | C11 探针通过后回到原文件。试玩现有示例不新建，小改不重走首次流程 |
| 首次 M1 V1.1 出包、构建环境异常 | [固件环境准备](../../docs/development/engineering/environment-setup.md)。旧版入口先读 [START.md](../../START.md) | 仅诊断时报告工具与文件状态，原请求含出包才继续[构建与交付](../play-build/SKILL.md#从源码生成-m1-应用) |
| 预览现有 BIN 受阻 | [固件预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin) · `doctor --target preview` | 只处理面板和运行时，恢复后使用原 BIN |
| 仅准备 IDF 或维护根目录练习 | [单独检查 IDF](../../docs/development/engineering/environment-setup.md#单独检查-esp-idf) | 只说明该工具链状态，不推断 M1 就绪 |

## 现场准备

1. 在 WorkBuddy 里使用作者选定的空白活动文件夹。确认完整路径简短、用英文且不含空格或特殊字符。收到[公开仓库链接](https://github.com/AICookie-Go/AICookie-Workshop)后，先读根目录 [START.md](../../START.md)，把本机所需的 `start.sh` 或 `start.ps1` 单独下载到活动文件夹。按 START.md 比对脚本的 SHA-256，匹配后才执行，已有文件不覆盖。不要克隆完整仓库或要求登录。
2. 在活动根目录选择一条 `setup`。仅诊断已准备好的环境使用 `doctor`。脚本优先用同层预放的同名平台 ZIP，否则匿名下载 v0.2.0 完整包。通过 SHA-256 校验后解压到 `AICookie-Workshop/`。工具环境在同层 `.aicookie/`，作品在 `AICookie-Workshop/ideas/`。遇到其他工程或校验失败时停止并保护原件。
3. 分别确认最小 S3 程序编译和本机 C11 编译、链接、运行结果。只复查 C11 时，在 Mac 用 `bash start.sh run tools/creator.py doctor`，Windows 用 `& .\start.ps1 run tools/creator.py doctor`。缺件查[活动包说明](../../docs/offline.md)或[试玩环境](../../docs/development/engineering/host-setup.md)，保留系统安全设置。

| 系统 | 首次准备 | 仅诊断 |
| --- | --- | --- |
| Mac（Apple 芯片） | `bash start.sh setup` | `bash start.sh doctor` |
| Windows x64 PowerShell | `& .\start.ps1 setup` | `& .\start.ps1 doctor` |

续改时留在活动根目录，用 `bash start.sh run tools/creator.py list` 或 `& .\start.ps1 run tools/creator.py list` 查找作品。脚本的参数路径从工程内部计算。旧版独立解压的工程仍可在原工程根目录使用 `bash tools/workshop.sh` 或 `& .\tools\workshop.ps1` 加 `setup`、`doctor` 或 `run …`，不迁移、不覆盖。

S3 编译验证不包含 M1 板级 SDK、实际作品、固件预览或设备测试。v0.4.0 入口在首次 `bin` 时才取 M1 构建包，优先复用活动目录的 `AICookie-M1-v0.4.0.zip`。出包另走[构建与测试](../../docs/development/engineering/build-and-test.md#生成独立应用)。

## 仅处理当前目标

- **仅诊断**时报告检查结果及可行的修复方式后停止。仅准备环境时可以编译验证所需的最小 S3 程序，复验后停止，不启动作品或生成 M1 应用。
- **需要安装**时只补缺项，先说明来源、影响和必要授权。保留其他版本和代理。不得索要凭据、设备备份、内部工程路径，或把未发布套件的问题转给创作者。
- **恢复任务**时只回到刚才中断的地方。不要重新进入本技能，不为解决一个步骤重复执行已经通过的步骤。分别报告已完成、受阻和未验证的部分。
