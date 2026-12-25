#!/usr/bin/env python3
"""Local authoring utilities for the single-file play.h API. No network or flash access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


# setup-host also invokes this file with python -I, which omits its directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_cc import host_command, python_command

from play_features import uses_services

MODULE = Path(__file__).resolve().parents[1]
INSTALLED = (MODULE / "preview-module.json").is_file()
ROOT = MODULE.parent if INSTALLED else MODULE
PREVIEW_VERSION = (MODULE / "iterations/PREVIEW_VERSION").read_text().strip()
EXTRA = MODULE / "examples/original"

IDEAS = ROOT / "ideas"
EXAMPLES = ROOT / "examples/original"
HOST = MODULE / "tools/m1_play"
API = HOST / "open/play.h"
SERVICE_API = HOST / "open/play_services.h"
VERSION_FILE = MODULE / "iterations/VERSION"


def service_fingerprint(source):
    if uses_services(source.read_bytes()):
        return hashlib.sha256(SERVICE_API.read_bytes()).hexdigest()
    return None


def capabilities():
    """Describe this preview without opening the network or touching any device."""
    return {
        "preview_version": PREVIEW_VERSION, "toolkit_version": toolkit_version(),
        "stage": "local-candidate",
        "header": SERVICE_API.relative_to(ROOT).as_posix(),
        "services_api_sha256": hashlib.sha256(SERVICE_API.read_bytes()).hexdigest(),
        "host": {"https_get": "ASYNC", "default_host": "api.open-meteo.com",
                 "allowed_hosts": os.getenv("AICOOKIE_NET_HOSTS", "api.open-meteo.com").split(","),
                 "offline": os.getenv("AICOOKIE_NET_OFFLINE") == "1",
                 "response_bytes": 4095, "storage": "PER_SOURCE_PATH",
                 "max_keys": 10, "value_bytes": 511, "cache_seconds": 300},
        "bundled_m1": {"network": "UNSUPPORTED", "persistent_store": "UNSUPPORTED",
                       "services_bin": "BLOCKED", "ordinary_play_h": "M1 V1.1"},
        "example": (EXTRA / "connected.c").relative_to(ROOT).as_posix(),
        "guide": (MODULE / "docs/development/services.md").relative_to(ROOT).as_posix(),
        "skill": (MODULE / "skills/play-services/SKILL.md").relative_to(ROOT).as_posix(),
        "live": "NOT RUN", "browser": "NOT RUN", "device": "NOT RUN",
    }


def toolkit_version():
    return VERSION_FILE.read_text(encoding="ascii").strip()


def compiler():
    # Keep CC selection in sync with workbuddy.py. Never hide a broken override.
    cc = (shutil.which(os.environ["CC"]) if os.getenv("CC") else
          shutil.which("cc") or shutil.which("clang") or shutil.which("gcc"))
    return os.path.abspath(cc) if cc else None


# No user code is included or executed by doctor.
PROBE = """#include <stdint.h>
#include <stdio.h>
_Static_assert(__STDC_VERSION__ >= 201112L, "C11 required");
int main(void) {
    uint32_t n = 42;
    printf("AICookie %u", (unsigned)n);
    return 0;
}
"""


def probe_compiler(cc):
    result = dict(compile="NOT RUN", link="NOT RUN", run="NOT RUN")
    if not cc:
        result["detail"] = ("CC 指定的编译器不可用，请核对路径或在当前终端清除 CC" if os.getenv("CC")
                            else "未找到本机 C11 编译器，请准备 Clang 或 GCC")
        return result
    stage = "compile"
    try:
        # macOS may have placeholders that launch an installer on first use.
        if sys.platform == "darwin" and cc in ("/usr/bin/cc", "/usr/bin/clang", "/usr/bin/gcc"):
            if subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True, timeout=10).returncode:
                raise ValueError("请先检查 Xcode 命令行工具及开发者目录")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            src, obj = folder / "probe.c", folder / "probe.o"
            exe = folder / ("probe.exe" if os.name == "nt" else "probe")
            src.write_text(PROBE, encoding="ascii")
            for stage, command, artifact in (
                ("compile", [*host_command(cc), "-std=c11", "-O2", "-c", src, "-o", obj], obj),
                ("link", [*host_command(cc), obj, "-o", exe, "-lm"], exe),
                ("run", [exe], None),
            ):
                proc = subprocess.run(command, cwd=tmp, capture_output=True, stdin=subprocess.DEVNULL,
                                      timeout=5 if stage == "run" else (180 if os.getenv("AICOOKIE_LITE") else 30))
                if proc.returncode:
                    detail = proc.stderr.decode(errors="replace").strip()[-500:]
                    raise ValueError(f"退出码 {proc.returncode} {detail}".strip())
                if artifact and (not artifact.is_file() or not artifact.stat().st_size):
                    raise ValueError(f"命令返回成功但未生成有效的 {artifact.name}")
                if stage == "run" and proc.stdout != b"AICookie 42":
                    raise ValueError("C11 探针运行结果不匹配")
                result[stage] = "PASS"
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        result.update({stage: "FAIL"}, detail=str(error))
    return result


def describe(path):
    if path.suffix != ".c" or path.is_symlink() or not path.is_file():
        raise ValueError("请选择普通的 .c 源文件")
    data = path.read_bytes()
    if not data.strip():
        raise ValueError("源码为空")
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(data).hexdigest()}


def create(name, example):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", name) or re.fullmatch(
            r"con|prn|aux|nul|com[0-9]|lpt[0-9]", name):
        raise ValueError("名称用小写字母开头，最多 40 个英文小写字母、数字、下划线或连字符")
    if IDEAS.is_symlink():
        raise ValueError("ideas 必须是本项目下的普通目录")
    IDEAS.mkdir(exist_ok=True)
    folder = EXTRA if example == "connected" else EXAMPLES
    source = folder / (example + ".c") if example else ROOT / "templates/original/play.c"
    path = IDEAS / (name + ".c")
    data = source.read_bytes()
    case = path.with_suffix(".test.json")
    if example == "connected" and (case.exists() or case.is_symlink()):
        raise FileExistsError("同名测试已存在，请换一个作品名")
    with path.open("xb") as handle:
        handle.write(data)
    if example == "connected":
        with case.open("xb") as handle:
            handle.write(source.with_suffix(".test.json").read_bytes())
    return dict(describe(path), next=f"{python_command()} workbuddy.py ideas/{path.name}")


def source_path(arg):
    path = Path(arg).absolute()
    if path.parent not in (IDEAS, EXAMPLES, EXTRA) or path.parent.is_symlink():
        raise ValueError("请选择本仓库 ideas/ 或 examples/original/ 下的单个作品")
    return path


def handoff(arg):
    path = source_path(arg)
    info = describe(path)
    if path.parent != IDEAS or not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}\.c", path.name):
        raise ValueError("交接时请选择 ideas/ 中用 new 创建的作品，示例请先另存为自己的作品")
    source = info["path"]
    action = "test" if path.with_suffix(".test.json").is_file() else "check"
    api = hashlib.sha256(API.read_bytes()).hexdigest()
    services = service_fingerprint(path)
    extra = (f"请按 WORKSHOP-PREVIEW.md 使用 v{PREVIEW_VERSION} 扩展，核对 play_services.h 摘要 {services}，先查询 capabilities。仅电脑端，"
             "保留原路径及独立存档，不能生成掌机应用。\n") if services else ""
    return (
        f"请在当前 AICookie 工程继续修改 {source}，读本地 README.md 入口表和 AGENTS.md，接口有变化才查 play.h。\n"
        f"工具链版本 v{toolkit_version()}。交接时的源码 SHA-256 为 {info['sha256']}，play.h 的 SHA-256 为 {api}。\n"
        f"{extra}先比对以上摘要。有差异就说明变更并保留现有文件，核对要改的版本。\n"
        "保留可恢复副本，只改本作品，保留没有要求更改的规则与操作。\n"
        f"审查源码和用例，改后执行 {python_command()} tools/creator.py {action} {source}，再用 {python_command()} workbuddy.py {source} 本机试玩。\n"
        "报告改动、实际按键结果、未验证项与新版本。不要上传、推送或操作设备。\n"
        "这次想改的是……"
    )


# Keep in sync with the bit masks in play.h. Replay only on an explicit "test".
KEYS = {name: 1 << i for i, name in enumerate(("A", "B", "UP", "DOWN", "LEFT", "RIGHT", "MENU", "HOME"))}


def case_input(steps):
    if not isinstance(steps, list) or not 2 <= len(steps) <= 2048:
        raise ValueError("用例需要 2 到 2048 帧，含首屏和至少一次后续验证")
    frames = []
    last_ms, previous, checked = -1, 0, False
    for i, step in enumerate(steps):
        if not isinstance(step, dict) or step.keys() - {"ms", "keys", "text", "rect"}:
            raise ValueError(f"第 {i+1} 帧仅支持 ms、keys、text、rect")
        ms, keys = step.get("ms"), step.get("keys", [])
        if type(ms) is not int or not last_ms < ms <= 0xffffffff or (i == 0 and (ms or keys)):
            raise ValueError(f"第 {i+1} 帧请核对时间，首帧为 0 毫秒、无按键，之后递增")
        if not isinstance(keys, list) or not all(isinstance(k, str) and k in KEYS for k in keys):
            raise ValueError(f"第 {i+1} 帧按键无效，可选 {', '.join(KEYS)}")
        if "text" in step and not (isinstance(step["text"], list) and step["text"] and
                                   all(isinstance(t, str) and t.strip() for t in step["text"])):
            raise ValueError(f"第 {i+1} 帧 text 应为非空字符串列表")
        if "rect" in step and not (isinstance(step["rect"], list) and len(step["rect"]) in (4, 5)
                                   and all(type(x) is int for x in step["rect"])):
            raise ValueError(f"第 {i+1} 帧 rect 需要 x、y、宽、高和可选的颜色值")
        if i and ("text" in step or "rect" in step):
            checked = True
        held = sum(KEYS[k] for k in set(keys))
        frames.append(f"{ms} {held} {held & ~previous} {int(i == 0)}\n")
        previous, last_ms = held, ms
    if not checked:
        raise ValueError("首屏之后至少要验证一处文字或矩形变化")
    return "".join(frames).encode("ascii")


def replay(exe, steps, frames):
    # Read incremental draw commands from the existing host driver, not screenshots.
    with tempfile.TemporaryFile() as output:
        subprocess.run([str(exe)], cwd=exe.parent, input=frames, stdout=output,
                       timeout=5, check=True)
        output.seek(0)
        for step in steps:
            texts, rects, present = [], [], False
            for raw in output:
                line = raw.decode("ascii").rstrip("\r\n")
                if line == ".":
                    break
                if line.startswith("t "):
                    texts.append(line.split(" ", 5)[-1])
                elif line.startswith("r "):
                    rects.append([int(x) for x in line.split()[1:]])
                elif line.startswith("p "):
                    present = True
            else:
                raise ValueError(f"{step['ms']} ms 未收到完整帧")
            missing = [t for t in step.get("text", []) if t not in texts]
            rect = step.get("rect")
            if missing or (rect and not any(r[:len(rect)] == rect for r in rects)) or (
                    (rect or "text" in step) and not present):
                raise ValueError(f"行为验证失败，预期 {step}，实际文字 {texts[:12]}，"
                                 f"矩形 {rects[:4]}，提交画面 {present}")
        if output.read(1):
            raise ValueError("主机返回了多余的帧")


def check(arg, *, behavior=False):
    path = source_path(arg)
    info = describe(path)
    api_digest = hashlib.sha256(API.read_bytes()).hexdigest()
    services = service_fingerprint(path)
    if behavior:
        case = path.with_suffix(".test.json")
        if case.is_symlink() or not case.is_file():
            raise ValueError(f"缺少同名用例 {case.name}，见 docs/development/behavior-tests.md")
        data = case.read_bytes()
        steps = json.loads(data)
        frames = case_input(steps)
    cc = compiler()
    if not cc:
        raise ValueError("缺少 C 编译器，请查看 WORKBUDDY.md")
    with tempfile.TemporaryDirectory() as tmp:
        # Only the explicit test command executes the linked program.
        target = Path(tmp) / ("play.exe" if os.name == "nt" else "play")
        subprocess.run([*host_command(cc), "-std=c11", "-O2", "-I", str(API.parent), str(HOST / "host/driver.c"),
                        str(path), "-o", str(target), "-lm"], cwd=tmp, check=True, timeout=90)
        def unchanged():
            if (describe(path) != info or hashlib.sha256(API.read_bytes()).hexdigest() != api_digest
                    or service_fingerprint(path) != services):
                raise ValueError("源码或接口发生变化，请重新检查")
            if behavior and case.read_bytes() != data:
                raise ValueError("行为用例发生变化，请重新验证")

        unchanged()
        result = dict(info, toolkit_version=toolkit_version(), api_sha256=api_digest, host_link="PASS", gameplay="NOT RUN",
                      browser="NOT RUN", firmware="NOT RUN", device="NOT RUN")
        if services:
            result.update(preview_version=PREVIEW_VERSION, services_api_sha256=services, live="NOT RUN", persistent_store="NOT RUN",
                          bundled_m1=capabilities()["bundled_m1"])
        if behavior:
            replay(target, steps, frames)
            unchanged()
            result.update(host_replay="PASS", frames=len(steps), case_sha256=hashlib.sha256(data).hexdigest(),
                          assertions=[s for s in steps if "text" in s or "rect" in s])
        return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest="action", required=True)
    commands.add_parser("version", help="显示创作者工具链版本，无需编译器或 Git")
    commands.add_parser("capabilities", help="查看联网和存档能力，不发起网络请求")
    commands.add_parser("doctor")
    commands.add_parser("list")
    new = commands.add_parser("new")
    new.add_argument("name")
    new.add_argument("--from-example", choices=sorted({f.stem for f in EXAMPLES.glob("*.c")} | {"connected"}))
    commands.add_parser("check").add_argument("source")
    commands.add_parser("test", help="执行可信的本机作品并回放同名 .test.json").add_argument("source")
    commands.add_parser("handoff", help="只打印交接给 AI 的指令和版本，不含源码").add_argument("source")
    a = ap.parse_args()
    if a.action == "capabilities":
        return capabilities()
    if a.action == "version":
        from module_versions import versions
        return dict(versions(), preview_version=PREVIEW_VERSION)
    if a.action == "handoff":
        return handoff(a.source)
    if a.action == "new":
        return create(a.name, a.from_example)
    if a.action == "list":
        listing = {folder.name: [f.name for f in sorted(folder.glob("*.c")) if not f.is_symlink()]
                for folder in (IDEAS, EXAMPLES) if not folder.is_symlink()}
        if INSTALLED:
            listing["preview_examples"] = [capabilities()["example"]]
        return listing
    if a.action in ("check", "test"):
        return check(a.source, behavior=a.action == "test")
    required = [API, SERVICE_API, HOST / "host/services.h", HOST / "host/services.py",
                MODULE / "tools/play_features.py", MODULE / "workbuddy.py", ROOT / "templates/original/play.c",
                *[HOST / "host" / x for x in ("driver.c", "preview.js", "index.html", "m1-front.png")]]
    missing = [f.relative_to(ROOT).as_posix() for f in required if not f.is_file()]
    cc = compiler()
    probe = probe_compiler(cc)
    ready = sys.version_info >= (3, 9) and not missing and probe["run"] == "PASS"
    return dict(toolkit_version=toolkit_version(), python=sys.version.split()[0],
                python_path=sys.executable, cc=cc, missing=missing,
                probe=probe, local_requirements_found=ready,
                next="检查可信作品并试玩" if ready else "见 docs/development/engineering/host-setup.md",
                browser="NOT RUN", firmware="NOT RUN", device="NOT RUN")


if __name__ == "__main__":
    try:
        result = main()
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2))
        if isinstance(result, dict) and result.get("local_requirements_found") is False:
            sys.exit(2)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"未完成。{error}")
