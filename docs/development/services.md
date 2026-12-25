# 联网和小存档

[接口头](../../tools/m1_play/open/play_services.h) · [完整 C 示例](../../examples/original/connected.c) · [AI 操作步骤](../../skills/play-services/SKILL.md)

活动目录先按 WORKSHOP-PREVIEW.md 准备扩展并复制示例。Mac 在活动最外层执行 `bash start-preview.sh run workbuddy.py ideas/my-weather.c`。Windows x64 将命令开头的 `bash start-preview.sh` 换成 `& .\start-preview.ps1`。维护者在完整源码根目录可将 `bash start-preview.sh run` 换成 `python3`，从 `examples/original/connected.c` 直接试玩。页面沿用原模拟器。首次停在 READY，方向键切换站点、保存选择并请求天气，A 普通读取，B 强刷。复位后显示 RESTORED 表示读回选择，再按 A 读取该站数据。默认端口占用时看命令返回的新地址，指定 `--port` 时尊重指定值。

数据来自 [Open-Meteo](https://open-meteo.com/en/docs)，示例只向该站发两个固定地点的公开预报查询。公开使用前核对[服务条款](https://open-meteo.com/en/terms)。服务暂不可达时保留错误和重试入口。

## 把服务加到自己的作品

保留 `play.h`，单独一行直接包含 `#include "play_services.h"`，不要包在条件编译或宏中。电脑端按此声明启用适配，扩展入口拒绝为这类作品生成 M1 应用。原有纯离线作品不必改动。只信任自己检查过的本机 C 代码，网络许可名单约束 SDK 请求，不提供执行沙箱。

| 动作 | 用法 |
| --- | --- |
| 选择或读取 | `net_get_async(url)` 返回 1 表示已接收，负值为错误。每页仅保留最后一次选择，切换时主动清空作品先前显示的数值。不能每帧重复请求 |
| 主动刷新 | `net_refresh_async(url)` 使用原 URL 并绕过新鲜缓存。无需随机参数，同一 URL 才能在断网时找回正确值 |
| 后续帧收取 | `net_poll(buf, sizeof buf)` 返回 0 等待，大于 0 为数据字节数，负值为错误。每个结果消费一次，调用后用 `net_status()` 辨别来源。示例使用静态 4096 字节缓冲，检查业务字段再展示 |
| 数据来源 | `NET_LIVE` 本次取得 HTTP 200 响应，`NET_CACHE` 使用 300 秒内同地址缓存，`NET_STALE` 请求失败或模拟断网后回退。枚举值属于 SDK。刷新时数值可能不变 |
| 异常 | `NET_ERROR` 网络或输入异常，`NET_DENIED` 主机或跳转被拒，`NET_TOO_LARGE` 容量不够，`NET_OFFLINE` 已知断网且无缓存，`NET_UNSUPPORTED` 未接入，`NET_BUSY` 资源不足。不可用时显示提示并允许重试 |
| 保存或读取 | `store_write(key, value)` 返回 0 表示接受。 `store_read(key, buf, cap)` 返回长度，0 表示不存在，负值表示错误。最多 10 键，每个键 1 至 23 个英文字母、数字或下划线，文本值 1 至 511 字节。避免每帧写入。接受写入并不保证落盘，持久性要靠重启复验 |

主机后台只发 HTTPS GET，默认允许 `api.open-meteo.com` 的 443 端口。URL 最多 511 个可见 ASCII 字节，拒绝嵌入账号、重定向及片段。响应限 4095 字节非空 UTF-8 文本。套接字超时 8 秒，仿真端约 12 秒后在后续帧结束等待。每个作品按源码绝对路径隔离，目录默认为 `活动根目录下的 .aicookie/play-services/`，最多 16 个地址。相同作品的多个页面共用存档，交互和当前请求分开。移动或改名会改变存档位置。不要在查询、响应或存档中放密钥和隐私数据。

在本次进程用 `AICOOKIE_NET_HOSTS` 指定审核过的域名列表，逗号分隔并替换默认值。用 `AICOOKIE_NET_CACHE` 指向隔离目录，`AICOOKIE_NET_OFFLINE=1` 只模拟服务层断网，不关闭电脑网络。Workshop 配套 M1 模块未接入这两项服务。

## 验证

接口脚本默认输出脱敏的错误类型。手动排障可在本次进程设置 `AICOOKIE_NET_DEBUG=1`，查看超时、证书或 HTTP 错误，避免把完整请求地址、响应或凭据放进日志。不要为通过联调关闭 TLS 校验或把缓存结果改判为 LIVE。

| 想确认什么 | 命令与依据 |
| --- | --- |
| 当前随仓能力 | `bash start-preview.sh run tools/creator.py capabilities` 只输出声明，不发请求 |
| 离线输入 | `bash start-preview.sh run tools/creator.py test ideas/my-weather.c` 验证同名用例，未请求外网 |
| 断网与重启 | `bash start-preview.sh run tools/m1_play/check_services.py` 只用回环地址与临时目录，隔离宿主缓存 |
| 真实联网 | `bash start-preview.sh run tools/m1_play/check_services.py --live` 两次对外请求，验证 LIVE → CACHE → LIVE，重启强制断网后同站 STALE、另一站 EMPTY。若上游不可达，实时验证应失败 |
| 自己的作品 | 用 `bash start-preview.sh run workbuddy.py ideas/my-tool.c`，替换为真实文件名。核对切换目标、连续刷新、断网重进和未缓存目标。记录实际读数和来源，存档要关闭后再打开 |

协议测试走原模拟器的 `/tick`，未自动操作浏览器。服务作品仅限电脑端。操作回放、实际联网与浏览器交互需分别验证。
