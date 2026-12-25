---
name: play-services
description: 仅在作品需要读取公开 HTTPS 小数据、刷新、缓存或跨重启保存时使用。普通离线创作和纯 UI 续改跳过。
---

# 给单文件作品接入数据

1. 确认数据源和动作。读[服务头](../../tools/m1_play/open/play_services.h)和[最小例](../../examples/original/connected.c)。环境已就绪就直接继续。活动目录从最外层按 WORKSHOP-PREVIEW.md 使用 `bash start-preview.sh run tools/creator.py capabilities`，Windows 换用 `& .\start-preview.ps1 run`。源码仓库用 `python3 tools/creator.py capabilities`。无需先跑 Git 历史、固件自检或全量测试。
2. 在自己的源文件里引入服务头，原模拟器负责处理网络与存储。避免改底层或另建网页。仅用可信的公开地址，发送位置、账号或敏感数据前先核对授权。需要鉴权、语音或长连接时说明缺口，保留原工程。
3. 初次请求或选择变化时清空上一项，排队一次，后续帧轮询。强刷用独立接口，URL 保持不变。展示实时、缓存、过期回退、无数据；出错后允许重试。存档包含对象身份，不能把旧值贴给新对象。未支持时留明确反馈。
4. 给实际作品写同名用例，检查操作前后的业务值。只在联网首次联调或排障时跑[接口验证](../../docs/development/services.md#验证)。演示接口验收仅覆盖底层。用原模拟器体验作者作品，按键后核对实际取数、缓存和异常显示。
5. 分开报告主机回放、真实请求、浏览器交互、M1 构建和上机结果。Workshop 的 M1 模块未接入服务，不为这类作品出包。交付停在作者指定阶段。
