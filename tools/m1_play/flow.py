"""Diagnose, build and preview M1 applications independently."""
import argparse
import hashlib
import json
import os
import socket
import tempfile
import webbrowser
from pathlib import Path
import re
import shutil
import subprocess
import sys
from performance import analyze
import time
from urllib.request import ProxyHandler, build_opener
import kit as kits

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[1] / "main/play_runtime"
sys.path.insert(0, str(HERE.parent))
from verify_firmware import verify_app
from idf_env import VERSION, resolve_idf
from module_versions import versions

MAX_APP = 0x260000  # Existing generator ceiling, not an upload or installation approval.


def level(title, chart):
    if not re.fullmatch(r"[A-Z][A-Z0-9 ]{0,11}", title):
        raise ValueError("Use 1–12 uppercase ASCII characters")
    if not re.fullmatch("[01]{16}", chart) or chart.count("1") != 8:
        raise ValueError("Use eight 0s and eight 1s")
    return f'#define PLAY_TITLE "{title}"\n#define PLAY_CHART "{chart}"\n'


def generate(kit, out, title=None, chart=None, play_source=None, hardware=None):
    profile = kits.profile(kit, hardware)
    if play_source is None:
        if profile:
            raise ValueError("联调版 Game SDK 支持 --source。旧双轨飞行 --title 需要外接配套完整版 SDK。")
        header = level(title, chart)
    else:
        if chart is not None or title is not None or play_source.suffix != ".c":
            raise ValueError("Pass a standalone .c source without flight parameters")
        code = play_source.read_bytes()
        if not code.strip():
            raise ValueError("Empty play source")
    if out.exists() or kit in out.parents:
        raise ValueError("Use a fresh output directory outside the SDK")
    if HERE.parents[1] in out.parents:
        raise ValueError("Keep generated projects and backups outside the repository")
    out.mkdir(mode=0o700, parents=True)
    shutil.copytree(kit / "game_sdk", out / "game_sdk", ignore=shutil.ignore_patterns(".git", "build"))
    table = profile["partitions"] if profile else "partitions.csv"
    shutil.copyfile(kit / table, out / "partitions.csv")
    if profile:
        # This macro belongs to the SDK component that actually compiles the driver.
        define = "AICOOKIE_LCD_" + profile["panel"].upper().replace("-", "_")
        with (out / "game_sdk/CMakeLists.txt").open("a", encoding="utf-8") as f:
            f.write("\ntarget_compile_definitions(${COMPONENT_LIB} PRIVATE " + define + "=1)\n")
    (out / "game0").mkdir()
    files = ("sdkconfig.defaults",) if profile else ("sdkconfig", "sdkconfig.defaults", "dependencies.lock")
    for filename in files:
        source = kit / "game0" / filename
        if source.is_file():
            shutil.copyfile(source, out / "game0" / filename)
    cache = kit / "game0/managed_components/espressif__esp_codec_dev"
    if not profile and cache.is_dir():
        shutil.copytree(cache, out / "game0/managed_components" / cache.name)
    main = out / "game0/main"
    if play_source is None:
        shutil.copytree(HERE / "src", main)
        (main / "level.h").write_text(header)
        metadata = dict(title=title, chart=chart)
    else:
        main.mkdir()
        shutil.copyfile(HERE / "open/play.h", main / "play.h")
        shutil.copyfile(HERE / "src/sound.c", main / "sound.c")
        (main / "play.c").write_bytes(code)
        metadata = dict(kind="source", source_sha256=hashlib.sha256(code).hexdigest())
        extra = definitions = ""
        if profile:
            shutil.copyfile(HERE / "open/game0_main.c", main / "game0_main.c")
            shutil.copytree(kit / "audio", out / "game0/components/m1_audio")
            extra = " m1_audio"
            definitions = 'target_compile_definitions(${COMPONENT_LIB} PRIVATE AICOOKIE_M1_V11=1)\n'
            metadata.update(versions(kit), **kits.describe(profile), sdk_stage=profile["status"],
                            app_limit_bytes=profile["app_limit_bytes"],
                            expected_partition_sha256=profile["partition_sector_sha256"])
        else:
            shutil.copyfile(HERE / "src/legacy_open.c", main / "game0_main.c")
            shutil.copyfile(HERE / "src/idf_component.yml", main / "idf_component.yml")
        (main / "CMakeLists.txt").write_text(
            'idf_component_register(SRCS "game0_main.c" "play.c" "sound.c"\n'
            '    INCLUDE_DIRS "." PRIV_REQUIRES game_sdk esp_timer esp_driver_i2s' + extra + ')\n' + definitions)
    if not profile and os.getenv("AICOOKIE_LITE"):
        # Legacy external kits use the codec supplied by the offline archive.
        cmake = main / "CMakeLists.txt"
        cmake.write_text(cmake.read_text().replace("PRIV_REQUIRES game_sdk", "PRIV_REQUIRES esp_codec_dev game_sdk"))
    shutil.copytree(RUNTIME, main / "play_runtime")
    sdk = out / "game_sdk"
    display = sdk / "game_display.c"
    source = kits.stage_display(display.read_text(encoding="utf-8"))
    shutil.copyfile(RUNTIME / "rgb565.h", sdk / "rgb565.h")
    display.write_text(source, encoding="utf-8")
    project = "flight" if play_source is None else "authored_play"
    config = """cmake_minimum_required(VERSION 3.22)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
idf_build_set_property(MINIMAL_BUILD ON)
list(APPEND EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/../game_sdk")
"""
    if profile:
        config += 'set(PROJECT_VER "' + app_label(metadata) + '")\n'
    config += f"project({project})\n"
    if play_source is None:
        config += 'target_link_options(flight.elf PRIVATE "-Wl,--wrap=game_profile_commit" "-Wl,--wrap=launcher_eeprom_init")\n'
    (out / "game0/CMakeLists.txt").write_text(config)
    (out / "level.json").write_text(json.dumps(metadata))


def digest(image):
    return hashlib.sha256(image.read_bytes()).hexdigest()


def image_path(out):
    return out / "game0/build" / ("authored_play.bin" if (out / "game0/main/play.c").exists() else "flight.bin")


def validate_image(image, limit=MAX_APP):
    if image.stat().st_size > limit:
        raise ValueError(f"BIN 超过当前构建上限 {limit} 字节")
    data = image.read_bytes()
    sha = verify_app(data, limit)
    if data[80:112].split(b"\0")[0] == b"aicookie_starter":
        raise ValueError("不能把 LVGL 练习固件当作 M1 应用")
    return sha


def app_label(metadata):
    return "dev-" + metadata["source_sha256"][:12] + "-" + metadata["hardware"]


def contains_lcd(data, metadata):
    # JD9853 unlock command, followed by a packed sequence of <B32sBH steps.
    # Match the entire table, including row order, zero padding and delays.
    n = 36 * metadata["lcd_init_steps"]
    for match in re.finditer(b"\xdf\x98\x53", data):
        table = data[match.start():match.start() + n]
        if len(table) == n and hashlib.sha256(table).hexdigest() == metadata["lcd_init_sha256"]:
            return True
    return False


def matched_panels(data):
    spec = kits.manifest(kits.BUNDLED)
    return [name for name, lcd in spec["panels"].items() if contains_lcd(data, lcd)]


def identify(image):
    """Identify a known init table only. An app cannot establish the device's layout."""
    sha = validate_image(image)
    data = image.read_bytes()
    matches = matched_panels(data)
    return dict(file=str(image), sha256=sha, matched_tables=matches, device="NOT RUN",
                note="仅识别独立应用中已知的初始化表。未命中或命中多表时需查源工程。板号和分区另核。")


def build(out, session=None, *, print_report=True):
    cmd, env = session or resolve_idf()
    metadata = json.loads((out / "level.json").read_text(encoding="utf-8"))
    bundled = metadata.get("adapter") == "m1-v11"
    limit = min(MAX_APP, kits.slot_limit(out / "partitions.csv"), metadata.get("app_limit_bytes", MAX_APP))
    if bundled:
        env = dict(env, IDF_COMPONENT_MANAGER="0", IDF_SKIP_CHECK_SUBMODULES="1")
    # Keep ESP-IDF's generic full-flash instructions out of the creator console.
    log_path = out / "build.log"
    print(f"ESP32-S3 · 正在构建独立应用，日志 {log_path}", flush=True)
    with log_path.open("wb") as log:
        proc = subprocess.run(cmd + ["-D", "IDF_TARGET=esp32s3", "app" if bundled else "build"],
                              cwd=out / "game0", env=env, stdout=log, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise ValueError(f"构建退出码 {proc.returncode}，请检查 {log_path}")
    image = image_path(out)
    sha = validate_image(image, limit)
    if bundled:
        table = (out / "game0/build/partition_table/partition-table.bin").read_bytes()
        sector_sha = hashlib.sha256(table.ljust(4096, b"\xff")).hexdigest()
        if sector_sha != metadata["expected_partition_sha256"]:
            raise ValueError("生成的分区表与 M1 V1.1 参考布局不同，请检查套件版本")
        header = image.read_bytes()
        if not contains_lcd(header, metadata) or matched_panels(header) != [metadata["panel"]]:
            raise ValueError("应用内 JD9853 初始化表与目标屏参不符")
        app_version = header[48:80].split(b"\0")[0].decode("ascii")
        if (header[80:112].split(b"\0")[0] != b"authored_play"
                or app_version != app_label(metadata)):
            raise ValueError("应用名称或内嵌的源码版本不符")
        metadata.update(app_version=app_version, lcd_verified=True, partition_sector_sha256=sector_sha)
    if "source_sha256" in metadata and digest(out / "game0/main/play.c") != metadata["source_sha256"]:
        raise ValueError("工程副本与原始源码摘要不一致")
    report = dict(metadata, target="esp32s3", idf=VERSION, file=str(image), bytes=image.stat().st_size,
                  sha256=sha, partitions_sha256=digest(out / "partitions.csv"),
                  limit_bytes=limit, kind="m1-app-candidate", device="NOT RUN")
    (out / "build-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if print_report:
        print(json.dumps(report, ensure_ascii=False), flush=True)
    return image


def preflight(args, target, *, built=None):
    checks, session = {}, None
    if target in ("build", "all"):
        checks["kit"] = kits.check("kit", args.kit, args.hardware)
        kit = checks["kit"]
        if (kit["status"] == "FOUND" and kit["source"] == "env" and "hardware" not in kit
                and not getattr(args, "title", None)):
            kit.update(status="INCOMPATIBLE", detail="M1_KIT 指向旧套件，不能自动选择旧版引脚",
                       next="使用 --kit sdk/m1 和 --hardware，或明确指定已核实的旧版 --kit")
        try:
            session = resolve_idf()
            checks["idf"] = dict(status="FOUND", version=VERSION, path=session[1]["IDF_PATH"])
        except ValueError as exc:
            checks["idf"] = dict(status="UNAVAILABLE", detail=str(exc),
                                 next="按环境教程复用或修复 IDF，若 SDK 缺失则先保留源码")
    if target in ("preview", "all"):
        for name in ("panel", "runtime"):
            checks[name] = kits.check(name, getattr(args, name))
    ready = all(item["status"] == "FOUND" for item in checks.values())
    report = dict(target=target, checks=checks, preflight_ok=ready,
                  build="PASS" if built else "NOT RUN", preview="NOT RUN", device="NOT RUN")
    if built and not ready:
        report["artifact"] = json.loads((built / "build-report.json").read_text(encoding="utf-8"))
    if args.mode == "doctor" or not ready:
        print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    if not ready:
        sys.exit(2)
    return {name: Path(item["path"]) for name, item in checks.items()}, session


def fresh_output(out):
    if out:
        return out.expanduser().resolve()
    parent = Path(os.environ.get("M1_OUTPUT") or Path.home() / ".aicookie/plays").expanduser().resolve()
    if HERE.parents[1] == parent or HERE.parents[1] in parent.parents:
        raise ValueError("M1_OUTPUT 必须在仓库外")
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="play.", dir=parent)) / "project"


def free_port(preferred):
    if not 0 <= preferred <= 65535:
        raise ValueError("端口超出范围")
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", preferred))
        except OSError:
            probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def preview_image(args, image, out, title):
    expected = validate_image(image)
    paths, _ = preflight(args, "preview", built=out)
    if out is None:
        out = fresh_output(None)
        out.mkdir()
    port = free_port(args.port if args.port is not None else int(os.getenv("M1_PREVIEW_PORT") or 56997))
    url = f"http://127.0.0.1:{port}/"
    log_path = out / "panel.log"
    print(f"Panel log: {log_path}", flush=True)
    local = build_opener(ProxyHandler({}))
    with log_path.open("w") as log:
        proc = subprocess.Popen([sys.executable, "-u", str(paths["panel"]), "--app", str(image),
            "--app-name", title, "--lcd-endian", "be", "--port", str(port),
            "--browser-runtime", str(paths["runtime"])], stdout=log, stderr=log,
            start_new_session=True)
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError(f"面板已退出，请检查 {log_path}")
            lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
            if any(line.strip().rstrip("/") == url.rstrip("/") for line in lines):
                with local.open(url + "device/app", timeout=5) as response:
                    received = hashlib.sha256(response.read(MAX_APP + 1)).hexdigest()
                if received != expected or digest(image) != expected:
                    raise RuntimeError("预览镜像与输入不一致")
                (out / "preview.sha256").write_text(expected, encoding="ascii")
                print(url, expected, flush=True)
                if args.open:
                    webbrowser.open(url)
                return
            time.sleep(.1)
        raise TimeoutError(f"预览超时，请检查 {log_path}")
    except BaseException:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)
        raise


def build_source(args):
    paths, session = preflight(args, "build")
    if args.title:
        if kits.profile(paths["kit"], args.hardware):
            raise ValueError("内置 SDK 仅用于单文件 --source，双轨飞行 --title 请指定配套完整版 --kit")
        kits.check_headers(paths["kit"] / "game_sdk", kits.FLIGHT_HEADERS)
    out = fresh_output(args.out)
    print(f"Project: {out}", flush=True)
    if out.exists() and args.title and args.legacy:
        expected = level(args.title, args.chart)
        if (out / "preview.sha256").exists() or (out / "game0/main/level.h").read_text() != expected:
            raise ValueError("已有其他或已确认的工程，请改用新目录")
    else:
        generate(paths["kit"], out, args.title, args.chart, args.source, args.hardware)
    image = build(out, session)
    if args.preview:
        print(f"已生成并保留应用候选 {image}，接下来单独检查固件预览。", flush=True)
        preview_image(args, image, out, args.source.stem if args.source else args.title)


def confirm(out, approved, adapter):
    if (out / "game0/components/m1_audio").is_dir():
        raise ValueError("联调版仅交付应用 BIN，不适用于旧临时写机流程")
    image = image_path(out)
    if not re.fullmatch("[0-9a-f]{64}", approved) or approved != (out / "preview.sha256").read_text() or digest(image) != approved:
        raise ValueError("Approval must match the exact preview")
    if digest(build(out)) != approved:
        raise ValueError("Build changed, preview again")
    subprocess.run(["bash", str(adapter.resolve()), str(image), approved], cwd=out, check=True)


def main(argv):
    # Preserve the original positional CLI for existing callers and the separate device gate.
    positional = len(argv) >= 2 and argv[1] in ("preview", "confirm") and argv[0] not in ("doctor", "build", "preview")
    if positional:
        legacy = ["build", "--preview"] if argv[1] == "preview" else ["confirm"]
        argv = legacy + ["--out", argv[0]] + argv[2:]
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("hardware", help="列出仓内已登记硬件，无需连接设备")
    probe = commands.add_parser("identify", help="核对已有应用 BIN 内的已知屏参，无需 IDF")
    probe.add_argument("--bin", type=Path, required=True)
    doctor = commands.add_parser("doctor")
    doctor.add_argument("--target", choices=("build", "preview", "all"), default="all")
    create = commands.add_parser("build")
    create.add_argument("--out", type=Path)
    create.add_argument("--preview", action="store_true")
    mode = create.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source", type=Path)
    mode.add_argument("--title")
    create.add_argument("--chart")
    view = commands.add_parser("preview")
    view.add_argument("--bin", type=Path, required=True)
    for item in (create, doctor):
        item.add_argument("--kit", type=Path)
        item.add_argument("--hardware", help="随仓套件必须指定目标，运行 flow.py hardware 查看")
    for item in (view, create, doctor):
        item.add_argument("--panel", type=Path)
        item.add_argument("--runtime", type=Path)
    for item in (view, create):
        item.add_argument("--open", action="store_true")
        item.add_argument("--port", type=int)
    install = commands.add_parser("confirm")
    install.add_argument("--approved-sha256", required=True)
    install.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    args.legacy = positional
    if args.mode == "identify":
        print(json.dumps(identify(args.bin), ensure_ascii=False, indent=2))
    elif args.mode == "hardware":
        spec = kits.manifest(kits.BUNDLED)
        rows = [kits.describe(kits.inspect("kit", kits.BUNDLED, key)) for key in spec["profiles"]]
        print(json.dumps(dict(current=spec["current"], profiles=rows), ensure_ascii=False, indent=2))
    elif args.mode == "doctor":
        preflight(args, args.target)
    elif args.mode == "build":
        if (args.title is None) != (args.chart is None):
            parser.error("Use --source alone or --title with --chart")
        build_source(args)
    elif args.mode == "preview":
        image = args.bin.expanduser().resolve()
        preview_image(args, image, None, image.stem)
    else:
        out = args.out.resolve()
        confirm(out, args.approved_sha256, HERE / "temporary-m1.sh")
        if image_path(out).name == "authored_play.bin":
            print("Device restored. Review play-specific results; no flight benchmark applied.")
            return
        result = analyze((out / "private/play.log").read_text())
        (out / "result.json").write_text(json.dumps(result, indent=2))
        print(result)
        sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(f"M1 · {exc}")
