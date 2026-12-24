"""Per-user, offline-only bootstrap and runner. Called by the two native launchers."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from verify_firmware import verify_app
from idf_env import resolve_idf

MANIFEST = HERE / "manifest.json"
WIN = os.name == "nt"
PLATFORM = "windows-x64" if WIN else "macos-arm64"
EXE = ".exe" if WIN else ""


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check(path, item):
    if not path.is_file():
        raise ValueError(f"缺少 {path.name}，请重新领取 {PLATFORM} 活动 ZIP")
    if path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
        raise ValueError(f"校验失败 {path.name}，请重新领取可信活动包")


def install(kit, items):
    src = ROOT / "sdk/lite/payload"
    print("正在校验本地工具包 …", flush=True)
    for item in items.values():
        check(src / item["file"], item)
    if shutil.disk_usage(kit).free < 3 * 1024**3:
        raise ValueError("请在精简环境所在磁盘预留 3 GiB 空间")
    with tempfile.TemporaryDirectory(dir=kit, prefix="unpack-") as staging:
        work = Path(staging)
        for key in ("idf", "xtensa", "zig", "wheels"):
            path = src / items[key]["file"]
            print(f"解压 {path.name}", flush=True)
            if path.suffix == ".zip":
                with zipfile.ZipFile(path) as z:
                    z.extractall(work)
            else:
                with tarfile.open(path, "r:xz") as tar:
                    tar.extractall(work, filter="data")
        requirements = HERE / f"requirements-{PLATFORM}.txt"
        if requirements.read_bytes() != (work / "wheels/requirements.txt").read_bytes():
            raise ValueError("Python 依赖清单与离线包不匹配")
        print("离线安装 Python 依赖、CMake 和 Ninja …", flush=True)
        subprocess.run([sys.executable, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
                        "install", "-q", "--no-cache-dir", "--no-compile", "--no-index",
                        "--find-links", str(work / "wheels"), "--require-hashes", "-r", str(requirements)],
                       cwd=work, check=True)
        for name in ("idf", "xtensa", items["zig"]["folder"], "espidf.constraints.v6.0.txt"):
            dest = kit / name
            if dest.exists():
                raise ValueError(f"已有未完成的安装 {dest}，请使用新的 AICOOKIE_WORKSHOP_HOME 目录")
            (work / name).rename(dest)


def environment(kit, items):
    py = kit / "python"
    site = py / ("Lib/site-packages" if WIN else "lib/python3.11/site-packages")
    scripts = py / ("Scripts" if WIN else "bin")
    zig = kit / items["zig"]["folder"] / ("zig" + EXE)
    cmake = site / "cmake/data/bin"
    xtensa = kit / "xtensa/bin"
    binaries = [Path(sys.executable), cmake / ("cmake" + EXE), scripts / ("ninja" + EXE),
                xtensa / ("xtensa-esp32s3-elf-gcc" + EXE), kit / "idf/tools/idf.py", zig]
    for path in binaries:
        if not path.is_file() or not path.resolve().is_relative_to(kit):
            raise ValueError(f"工具缺失或路径不符 {path}，请在新目录重新准备环境")
    for name in list(os.environ):
        if name.startswith(("IDF_", "ESP_", "PYTHON", "ZIG_", "CMAKE_")) or name in (
                "CC", "CXX", "SDKROOT", "VIRTUAL_ENV", "SDKCONFIG", "SDKCONFIG_DEFAULTS",
                "CPATH", "LIBRARY_PATH", "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH", "PIP_CONFIG_FILE"):
            del os.environ[name]
    paths = [cmake, scripts, Path(sys.executable).parent, xtensa, kit / "idf/tools"]
    if WIN:
        system = Path(os.environ["SystemRoot"])
        paths += [system / "System32", system]
    else:
        paths += ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]
    os.environ.update(PATH=os.pathsep.join(map(str, paths)), CC=str(zig), AICOOKIE_LITE="1",
                      IDF_PATH=str(kit / "idf"), IDF_TOOLS_PATH=str(kit), IDF_TARGET="esp32s3",
                      IDF_PYTHON_ENV_PATH=str(py), IDF_COMPONENT_MANAGER="0", IDF_SKIP_CHECK_SUBMODULES="1",
                      PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", PYTHONUTF8="1",
                      ZIG_GLOBAL_CACHE_DIR=str(kit / "zig-global"), ZIG_LOCAL_CACHE_DIR=str(kit / "zig-local"))
    return binaries


def probe(kit, build):
    directory = kit / "probe"
    image = directory / "build/workshop_probe.bin"
    command, env = resolve_idf()
    if build:
        print("正在编译 ESP32-S3 最小程序，首次耗时较长 …", flush=True)
        (directory / "main").mkdir(parents=True, exist_ok=True)
        (directory / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.22)\nset(PROJECT_VER "0.2.0")\n'
            'include($ENV{IDF_PATH}/tools/cmake/project.cmake)\n'
            'idf_build_set_property(MINIMAL_BUILD ON)\nproject(workshop_probe)\n', encoding="ascii")
        (directory / "main/CMakeLists.txt").write_text('idf_component_register(SRCS "probe.c")\n', encoding="ascii")
        (directory / "main/probe.c").write_text(
            '#include "sdkconfig.h"\n#ifndef CONFIG_IDF_TARGET_ESP32S3\n#error Wrong target\n#endif\n'
            'void app_main(void) {}\n', encoding="ascii")
        log = kit / "probe.log"
        with log.open("wb") as stream:
            result = subprocess.run(command + ["-DIDF_TARGET=esp32s3", "app"], cwd=directory, env=env,
                                    stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise ValueError(f"ESP32-S3 编译失败，详见 {log}")
    digest = verify_app(image.read_bytes())
    action = "编译和镜像校验" if build else "复核工具版本和已编译镜像"
    print(f"ESP32-S3 PASS · {action} · {image.stat().st_size} B · SHA-256 {digest}", flush=True)
    return digest


def host():
    output = subprocess.run([sys.executable, "tools/creator.py", "doctor"], cwd=ROOT, capture_output=True)
    if output.returncode:
        detail = (output.stdout + output.stderr).decode("utf-8", errors="replace")
        raise ValueError(f"电脑 C11 检查失败\n{detail}")
    print("电脑 C11 PASS · 已编译、链接并运行测试程序。浏览器和设备另行验证。", flush=True)


def main(kit, action, *args):
    start = time.monotonic()
    if (sys.version_info[:3] != (3, 11, 15) or
            (platform.system(), platform.machine().lower()) not in (("Darwin", "arm64"), ("Windows", "amd64"))):
        raise ValueError("请使用与系统匹配的活动包和自带 Python")
    manifest = json.loads(MANIFEST.read_bytes())
    fingerprint = sha(MANIFEST)
    kit = Path(kit).resolve()
    if kit.name != fingerprint[:12] or kit.is_relative_to(ROOT) or not Path(sys.executable).resolve().is_relative_to(kit):
        raise ValueError("请从活动根目录使用 workshop 脚本，工具路径须在工程外")
    if not str(kit).isascii() or " " in str(kit):
        raise ValueError("请将 AICOOKIE_WORKSHOP_HOME 指向有写权限的英文无空格短路径")
    if (ROOT / "iterations/VERSION").read_text(encoding="ascii").strip() != manifest["version"]:
        raise ValueError("工具版本与活动包不匹配")
    items = manifest["platforms"][PLATFORM]
    state = kit / "installed.json"
    if not state.exists():
        if action != "setup":
            raise ValueError("请先执行 setup")
        lock = kit / ".installing"
        lock.mkdir()
        try:
            install(kit, items)
            binaries = environment(kit, items)
            record = {"manifest": fingerprint, "files": {str(p.relative_to(kit)): sha(p) for p in binaries}}
            state.write_text(json.dumps(record, indent=2), encoding="utf-8")
        finally:
            lock.rmdir()
    else:
        binaries = environment(kit, items)
        record = json.loads(state.read_bytes())
        if record["manifest"] != fingerprint:
            raise ValueError("缓存与要求的环境不一致")
        if action != "run":
            print(f"复用 {kit}", flush=True)
            for path in binaries:
                if sha(path) != record["files"][str(path.relative_to(kit))]:
                    raise ValueError(f"工具校验失败 {path.name}，请更换安装目录")
    receipt = kit / "probe.sha256"
    if action == "run":
        if not receipt.exists():
            raise ValueError("未完成首次编译，请执行 setup")
        if not args or Path(args[0]).suffix != ".py":
            raise ValueError("用法  run tools/creator.py doctor")
        script = (ROOT / args[0]).resolve()
        if not script.is_relative_to(ROOT) or not script.is_file():
            raise ValueError("仅运行当前活动包内的可信 Python 脚本")
        command = [sys.executable, str(script), *args[1:]]
        if not WIN:
            os.execv(sys.executable, command)
        return subprocess.call(command, cwd=ROOT)
    if action not in ("setup", "doctor") or args:
        raise ValueError("用法  setup | doctor | run 脚本 [参数...]")
    if not receipt.exists() and action == "doctor":
        raise ValueError("尚无编译记录，请先执行 setup")
    if receipt.exists():
        if probe(kit, False) != receipt.read_text(encoding="ascii"):
            raise ValueError("上次的 S3 镜像已改变，请检查安装目录")
    else:
        receipt.write_text(probe(kit, True), encoding="ascii")
    host()
    print(f"活动环境 v{manifest['version']} · {PLATFORM} · 检查完成 {time.monotonic()-start:.1f} 秒")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(*sys.argv[1:]))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, tarfile.TarError, zipfile.BadZipFile) as error:
        sys.exit(f"未完成。{error}")
