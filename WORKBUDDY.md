# 用 WorkBuddy 或 Codex 做第一个作品

> v0.5.0 的 `setup` 自动获取并校验[电脑试玩扩展](WORKSHOP-PREVIEW.md)。首次准备或升级时运行一次。之后复用原活动目录，打开每次试玩实际打印的网址。联网与小存档仅限电脑端。

装好 WorkBuddy，确认可以对话。新建一个本地空白文件夹，例如 `AICookieLab`，用 WorkBuddy 打开后发送[首页指令](README.md#复制给-ai)。助手将按[启动指引](START.md)配置当前文件夹。无需自行选择包、配置 Python 或登录 GitHub。首次需要网络，活动现场也可由组织者提供[备用包](docs/offline.md)。

等助手分别说明 **S3 编译验证**、**电脑 C11 检查** 和 **试玩扩展 v0.5.0** 的结果。工作区保留 `.aicookie/` 环境和 `AICookie-Workshop/` 工程。下次打开最外层，按根目录的 `AGENTS.md` 继续。

## 第一次说什么

三项通过后，告诉助手你想做什么。比如下面这句。

> 做一个九宫格点灯游戏，方向键移动，A 翻转当前灯和相邻灯，全部亮起就赢，B 重开。请按 AGENTS.md 直接实现并启动本机试玩。

如果 AI 只给出文字，告诉它“请在这个文件夹里写源码并运行”。想换玩法，直接描述第一步操作、结果和目标。例如让画板记录每天喝水的杯数，或把接星星改成分类回收。

也可以做工具，比如“做一个秒表，A 开始、暂停或继续，暂停时按 B 清零”。可按[能力索引](examples/README.md)查看现有例子。

## 如何改第二版

> 保留刚才的作品和操作。加入步数显示，赢了以后告诉我用了几步。请在同一份源码上改，重启原试玩页并验证。

作品在 `AICookie-Workshop/ideas/` 下，默认不会提交 Git。续改时直接说作品名和修改内容，不必重复首次指令。若要再做一件，明确说“新建”，原作留在原处。把完整项目文件夹留在电脑上。换一个 AI 继续时，把这个文件夹和作品名交给它。只移动源码时也要保留版本、玩法说明和素材授权。

## 换一个 AI 继续改

在原活动文件夹的最外层让 AI 执行下面的命令，换成你的实际文件名。Windows 将 `bash start.sh` 替换为 `& .\start.ps1`。

```sh
bash start.sh run tools/creator.py handoff ideas/my-star.c
```

命令会打印一段可复制的指令，包含相对路径、当前源码和接口的 SHA-256。它不包含源码正文，也不会上传文件。若交接文本提到内层的 tools/workshop，请按最外层 AGENTS.md 将命令前缀换为 start.sh 或 start.ps1。让新助手打开**同一份本地工程**，粘贴这段话，在最后补充修改要求，例如“每接五颗星，奖励一次漏接机会，其他规则不动”。若文件已变，先核对最新版本。

换电脑前先[备份自己的源码、用例和素材](docs/development/project-handoff.md#备份作品)。记录 `AICookie-Workshop/iterations/VERSION`，在新电脑上用对应系统的启动脚本准备好工具后[恢复作品](docs/development/project-handoff.md#换电脑后恢复)。新 ZIP 不含你的个人作品。

## 第一次准备电脑

普通参与者只需发送[首页指令](README.md#复制给-ai)。如果想自己操作，在最外层活动目录选择一行。

| 系统 | 首次安装或复用 | 核对环境 |
| --- | --- | --- |
| Mac（Apple 芯片） | `bash start.sh setup` | `bash start.sh doctor` |
| Windows x64（PowerShell） | `& .\start.ps1 setup` | `& .\start.ps1 doctor` |

首次准备使用活动包里的 S3 Lite，在当前活动目录的 `.aicookie/` 内准备 Python 和构建工具。助手要分开告诉你两件事。

- **S3 编译验证**会试着编译一个最小程序。通过说明工具能编译这个程序。它不能直接安装到掌机。
- **电脑试玩检查**会确认这台电脑能不能编译、链接和运行 C 程序。如果少了电脑的 C 编译器，按[电脑试玩环境](docs/development/engineering/host-setup.md)补缺，再检查这一项。

如果提示找不到资源或校验不符，请保留原文件，把出错步骤、系统和包版本告诉组织者，按[活动包说明](docs/offline.md)补齐。续改时已有工具可以直接复用。

## 自己跑一遍

首次准备完成后，在同一个活动目录用本机浏览器试玩秒表。按 A 开始，再按一次暂停，按 B 清零。

**Mac（Apple 芯片）**

```bash
bash start.sh run workbuddy.py examples/original/stopwatch.c
```

**Windows x64（PowerShell）**

```powershell
& .\start.ps1 run workbuddy.py examples/original/stopwatch.c
```

想改成自己的作品，可说“请把秒表另存为我的作品，增加一次计时记录，保留原示例”。同名时先选新名字。程序会在本机执行 C 代码，只使用可信源码。

想单独核对逻辑，可让助手按[作品测试说明](docs/development/behavior-tests.md)执行本机回放。结果与浏览器实际试玩分别记录。

## 常见情况

| 情况 | 处理方式 |
| --- | --- |
| 无法访问 GitHub | 使用组织方的[活动包](docs/offline.md)。若还缺资源，请组织者协助。WorkBuddy 对话仍需联网 |
| 没有自动开网页 | 打开终端实际输出的本机网址，确认能按键和看到变化 |
| 端口已占用 | 默认自动改用空闲端口，只打开新输出的网址。显式指定端口失败可改用 `--port 0`，使用新地址 |
| 改完仍是旧版 | 保存后在自己的运行终端按 Ctrl+C，再用原命令、同端口加 `--no-open` 启动。核对新地址和作品标题，必要时打开新页面 |
| 缺少硬件能力 | 先看[接口清单](docs/sdk.md)。麦克风、联网和持久化都需要额外接口 |

## 满意后再考虑掌机

先查[设备选择表](M1-BUILD.md#核对设备)。1.2.0 有 TN 和 IPS 两种，屏幕不明时先核对。已确认 1.2.1 IPS 的原作可直接[复制旧作升级提示词](M1-BUILD.md#给原开发助手的提示词)。旧入口按 [START.md](START.md#已有-v030-活动文件夹) 另存为 `start-060.sh` 或 `start-060.ps1`，把下表脚本名改成相应名称。

### 自己生成 BIN

示例仅用于 1.2.1 IPS，其他组合按表替换 `--hardware` 值。确认 `setup` 已完成，在最外层活动文件夹按系统选一条。假如源码在 `AICookie-Workshop/ideas/foo.c`，命令里只写 `ideas/foo.c`。

| 系统 | 生成自己作品的应用 | 用原版秒表试一次 |
| --- | --- | --- |
| Apple 芯片 Mac | `bash start.sh bin ideas/foo.c --hardware m1-121-ips` | `bash start.sh bin examples/original/stopwatch.c --hardware m1-121-ips` |
| Windows x64 PowerShell | `& .\start.ps1 bin ideas/foo.c --hardware m1-121-ips` | `& .\start.ps1 bin examples/original/stopwatch.c --hardware m1-121-ips` |

首次生成时，脚本先找活动目录里的 `AICookie-M1-v0.6.0.zip`。没有预放这个文件就从[工作坊发布页](https://github.com/AICookie-Go/AICookie-Workshop/releases/tag/v0.6.0)获取，校验后安装到 `AICookie-Workshop/m1-v0.6.0/`。后续构建可离线复用，WorkBuddy 对话仍需联网。网络不稳时见[现场备用说明](docs/offline.md)。

### 找到这次的文件

每次构建都使用 `builds/` 下的新目录。打开助手给出的本次目录，秒表对应 `stopwatch-m1-121-ips.bin`，自己的 `foo.c` 对应 `foo-m1-121-ips.bin`。把同一目录里的 `build-report.json` 一起留好，便于日后核对源码和版本。构建失败时保留原作，别把上一次的 BIN 当成这次结果。

这里生成的是 **M1 V1.1 用户槽应用**，不适用于 M1 V1.0 或整机烧录。[预览已有 BIN](docs/development/engineering/simulator-testing.md#预览已有-bin)还需要单独的预览工具。构建不包含设备安装和公开发布。原生 Windows 与掌机实际显示、按键、音频和退出仍需验证。
