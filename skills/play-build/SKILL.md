---
name: play-build
description: 从指定作品源码生成 M1 独立应用 BIN，或按明确请求验证根目录练习固件。仅试玩、续改、诊断环境或预览现有 BIN 时跳过。
---

# 构建与交付

## 先判断有没有必要构建

- **现场首次准备或验证 S3 Lite**　按[环境技能](../play-setup/SKILL.md#现场准备)执行。最小程序验证通过也不交付 M1 BIN。
- **已有 BIN，只想预览**　直接按[固件预览](../../docs/development/engineering/simulator-testing.md#预览已有-bin)核对已有镜像，无需作品源码。
- **已有作品，只想在电脑上看效果**　用[现场入口](../../WORKBUDDY.md#自己跑一遍)运行可信的原文件，不创建新作品。
- **只要求准备或检查**　按[环境技能](../play-setup/SKILL.md)中匹配的一行执行后结束。

## 从源码生成 M1 应用

工作坊 v0.2.0 的正式板级 SDK 待提供。已配置现场工具时，在根目录用 `bash tools/workshop.sh run tools/m1_play/flow.py doctor --target build` 或 Windows PowerShell 的 `& .\tools\workshop.ps1 run tools/m1_play/flow.py doctor --target build` 核对。套件缺失时保留作品，说明具体结果，勿用 S3 探针或练习镜像代替。

1. 确认创作者选定的源码与预期版本，保留当前修改。有可用环境时直接读[构建与测试](../../docs/development/engineering/build-and-test.md#生成独立应用)。首次准备、换机或报缺项时才转[环境准备](../../docs/development/engineering/environment-setup.md#先检查现有环境)，解决后从本步继续。
2. 根据请求选择只构建或构建并预览。缺预览工具不影响构建。只出包时不启动面板。
3. [核对本次结果](../../docs/development/engineering/build-and-test.md#核对本次结果)。交付本次工程、源码摘要、应用 BIN 路径、目标、大小和摘要。若预览失败，保留已成功的产物，使用原 BIN 恢复。不把旧包当作本次结果。
4. 到用户请求的阶段结束，明确未执行的项目。练习包不得代替 M1，构建和预览均不包含安装、推送或发布授权。

## 仅在明确维护 LVGL 根工程时

依照[根目录练习与仓库检查](../../docs/development/engineering/build-and-test.md#根目录练习与仓库检查)执行匹配目标的命令，保留报告与同版 ELF、MAP。练习镜像不用于 M1。
