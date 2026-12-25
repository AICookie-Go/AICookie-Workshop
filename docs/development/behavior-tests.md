# 给单个作品写一个可复现的测试

先写清输入和预期变化，再让 AI 实现。按需求验收，不以编译成功或随时间变化的画面代替按键验证。

| 目的 | 在仓库根目录执行 | 能证明什么 |
| --- | --- | --- |
| 只检查源码 | `python3 tools/creator.py check ideas/clock.c` | 本机编译链接成功，不执行作品 |
| 按步骤回放 | `python3 tools/creator.py test ideas/clock.c` | 包含编译。使用原有主机驱动执行指定代码，核对用例要求的绘制指令和画面提交 |
| 浏览器试玩 | `python3 workbuddy.py ideas/clock.c` | 需实际观察画面并操作，才能报告交互结果 |

`test` 和试玩直接运行本机原生程序，没有沙箱。审查源码、依赖和用例后再运行。未提供用例时，`test` 会退出并提示缺项。

## 例子

对 [stopwatch.c](../../examples/original/stopwatch.c) 运行 `python3 tools/creator.py test examples/original/stopwatch.c`。测试读取同目录下的 [stopwatch.test.json](../../examples/original/stopwatch.test.json)。下方是一个更短的例子。

```json
[
  {"ms": 0, "text": ["READY", "00:00.00"]},
  {"ms": 100, "keys": ["A"], "text": ["RUNNING"]},
  {"ms": 1100, "text": ["00:01.00"]},
  {"ms": 1200, "keys": ["A"], "text": ["PAUSED", "00:01.10"]}
]
```

- 每项为一次输入采样。首帧从 0 毫秒开始且不按键。之后时间递增，最多 2048 帧，不自动补帧。连续运动场景按合理间隔采样。
- `keys` 写当前按住的键名，参考 [play.h](../../tools/m1_play/open/play.h)，去掉 `KEY_`。省略代表松开全部。连续两次按同一键需要中间有一次松开。
- `text` 逐条精确匹配本帧新输出的文本。**静止帧不要写 `"text"` 断言**：回放只检查本帧新发出的绘制命令，不维护帧缓冲状态；若该帧未重绘文字，`creator.py test` 会报实际文字 `[]`。`rect` 匹配一个矩形的左上角、宽高和可选 RGB565 色值，如 [画板用例](../../examples/original/ink.test.json)。有断言的帧还要提交刷新。首帧之后至少验证一次。回放进程超时为 5 秒。
- 结果中的 `host_replay` 只表示指定步骤通过。它不检查实际像素、完整玩法、设备或固件。遇到失败先看出错时间、输入和实际输出，再检查规则或实现。没有自动断言的行为列出人工操作与预期。

作品源码与同名用例一同保存在 `ideas/`，默认不上传。用例不打进固件。续改只需补受影响的用例，保留原有规则的检查。
