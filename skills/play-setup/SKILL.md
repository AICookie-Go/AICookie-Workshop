---
name: play-setup
description: 线下首次安装或复用 S3 Lite，分别确认最小程序编译和本机 C11 试玩工具。日常续改复用原环境，专项检查只处理对应缺项。
---

# 按任务准备环境

从当前请求和已有文件选**一行**。只读对应教程。目标已经明确就不要再问。先确认本机或远程、系统、架构和当前终端，复用本次检查结果。避免扫描整盘或修改全局配置。

| 当前任务 | 读取与检查 | 什么时候结束 |
| --- | --- | --- |
| 首次参加工作坊、换机或活动包报错 | 见下方[现场准备](#现场准备)。使用组织方的本地包 | 两项通过后回到作者的目标。仅准备工具时报告结果即停 |
| 电脑试玩、主机回放或续改缺工具 | [电脑试玩环境](../../docs/development/engineering/host-setup.md) · Bash 或 PowerShell 入口可在没有 Python 时启动 | C11 探针通过后回到原文件。试玩现有示例不新建，小改不重走首次流程 |
| 首次 M1 出包、构建环境异常 | [固件环境准备](../../docs/development/engineering/environment-setup.md) · `doctor --target build` | 确认构建 SDK 与 IDF。原请求包含出包才继续[构建与测试](../../docs/development/engineering/build-and-test.md#生成独立应用) |
| 预览现有 BIN 受阻 | [固件预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin) · `doctor --target preview` | 只处理面板和运行时，恢复后使用原 BIN |
| 仅准备 IDF 或维护根目录练习 | [单独检查 IDF](../../docs/development/engineering/environment-setup.md#单独检查-esp-idf) | 只说明该工具链状态，不推断 M1 就绪 |

## 现场准备

1. 在活动包根目录确认 `iterations/VERSION`，保护已有 `ideas/` 和未保存的修改。首次准备只选本机对应的一条 `setup`。只诊断使用 `doctor`。正常续改直接用 `run`。
2. 核对 S3 Lite 最小程序的编译结果，再核对本机 C11 编译、链接和运行结果。两项分别报告。已经通过的检查不用重复。只复查 C11 时，用表内入口加 `run tools/creator.py doctor`。
3. S3 资源有误按[活动包说明](../../docs/offline.md)核对系统、版本和缺件。缺本机编译器按[试玩环境](../../docs/development/engineering/host-setup.md)处理。请组织方解决缺包，勿要求参与者访问私仓、关闭系统防护或重装整套工具。

| 系统 | 首次准备 | 仅诊断 |
| --- | --- | --- |
| Mac（Apple 芯片） | `bash tools/workshop.sh setup` | `bash tools/workshop.sh doctor` |
| Windows x64 PowerShell | `& .\tools\workshop.ps1 setup` | `& .\tools\workshop.ps1 doctor` |

S3 编译验证不包含 M1 板级 SDK、实际作品、固件预览或设备测试。正式出包另走[构建与测试](../../docs/development/engineering/build-and-test.md#生成独立应用)。

## 仅处理当前目标

- **仅诊断**时报告检查结果及可行的修复方式后停止。仅准备环境时可以编译验证所需的最小 S3 程序，复验后停止，不启动作品或生成 M1 应用。
- **需要安装**时只补缺项，先说明来源、影响和必要授权。保留其他版本和代理。不得索要凭据、设备备份、私仓路径，或把未发布套件的问题转给创作者。
- **恢复任务**时只回到刚才中断的地方。不要重新进入本技能，不为解决一个步骤重复执行已经通过的步骤。分别报告已完成、受阻和未验证的部分。
