"""Build one local play.h work with the pinned Workshop module and Lite toolchain."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sys

MODULE = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_module(root):
    # The native launcher has already authenticated module.json and this script.
    info = json.loads((root / "module.json").read_bytes())
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"不支持链接 {path.name}")
        if path.is_file() and path != root / "module.json":
            files[path.relative_to(root).as_posix()] = digest(path)
    if files != info["files"] or info["version"] != (root / "iterations/VERSION").read_text().strip():
        raise ValueError("M1 模块文件缺失或已改变。请移走该版本的模块目录后重试，保留作品。")


def select_source(app, name):
    path = Path(name)
    if (path.parent not in (Path("ideas"), Path("examples/original"))
            or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\.c", path.name)):
        raise ValueError("请指定 ideas/ 或 examples/original/ 下的单个英文文件名，例如 ideas/my-game.c")
    source = app / path
    if not source.is_file() or source.resolve() != source or not source.stat().st_size:
        raise ValueError(f"找不到有效的本地作品 {path}")
    return source


def build(name, hardware):
    app = Path.cwd().resolve()
    if (os.getenv("AICOOKIE_LITE") != "1" or MODULE.parent != app
            or Path(os.environ.get("M1_OUTPUT", "")).resolve() != app.parent / "builds"):
        raise ValueError("请在活动根目录通过启动脚本的 bin 命令调用")
    source = select_source(app, name)
    before = digest(source)
    verify_module(MODULE)
    api = Path("tools/m1_play/open/play.h")
    if digest(app / api) != digest(MODULE / api):
        raise ValueError("试玩和 M1 的 play.h 不同，请核对活动包与模块版本")
    sys.path.insert(0, str(MODULE / "tools/m1_play"))
    import flow
    kit = MODULE / "sdk/m1"
    if not flow.kits.inspect("kit", kit, hardware=hardware):
        raise ValueError("需要 M1 V1.1 Game SDK")
    session = flow.resolve_idf()
    out = app.parent / "builds" / secrets.token_hex(5)
    flow.generate(kit, out, play_source=source, hardware=hardware)
    try:
        image = flow.build(out, session, print_report=False)
    except ValueError as exc:
        # Surface the first relevant error without echoing IDF's unrelated flash instructions.
        log = out / "build.log"
        if log.is_file():
            with log.open(encoding="utf-8", errors="replace") as lines:
                for line in lines:
                    match = re.search(r"play\.c:(\d+)(?::\d+)?: (?:fatal )?error: (.+)", line)
                    if match:
                        raise ValueError(f"{source.name} 第 {match[1]} 行 · {match[2]}\n{exc}") from exc
        raise
    report = out / "build-report.json"
    data = json.loads(report.read_bytes())
    if data["source_sha256"] != before or digest(source) != before:
        raise ValueError("构建期间作品已更改，请在保存后重新出包")
    if data["hardware"] != hardware:
        raise ValueError("出包硬件与所选目标不同，请核对构建模块")
    result = out / f"{source.stem}-{hardware}.bin"
    shutil.copyfile(image, result)
    if digest(result) != data["sha256"]:
        raise ValueError("交付文件核对失败")
    data.update(file=str(result), source=source.relative_to(app).as_posix(),
                api_sha256=digest(MODULE / api), module_sha256=digest(MODULE / "module.json"))
    report.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False), flush=True)
    print(f"{hardware} · {data['panel_model']} · 应用 BIN 校验通过，{data['bytes']} 字节，未连接设备。\n{result}\n{report}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[2] != "--hardware" or not sys.argv[3]:
        sys.exit("用法  bin ideas/my-game.c --hardware <目标编号>")
    try:
        build(sys.argv[1], sys.argv[3])
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"M1 · {exc}")
