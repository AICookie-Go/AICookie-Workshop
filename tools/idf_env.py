"""Resolve a local ESP-IDF session for both firmware targets, without shell edits."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from verify_firmware import CONFIG, ROOT

VERSION = CONFIG["esp_idf"]
SERIES = VERSION.rsplit(".", 1)[0]
PYTHON = "Scripts/python.exe" if os.name == "nt" else "bin/python"


def _installations():
    """Only examine explicit settings, Espressif records and standard install locations."""
    home = Path.home()
    versioned = home / f".espressif-v{VERSION}"
    roots = [versioned, home / ".espressif"]
    if os.name == "nt":
        roots.extend([Path("C:/Espressif"), Path("C:/esp")])
    if os.environ.get("IDF_TOOLS_PATH"):
        roots.insert(0, Path(os.environ["IDF_TOOLS_PATH"]).expanduser())
    if os.environ.get("IDF_PATH"):
        for root in dict.fromkeys(roots):
            yield Path(os.environ["IDF_PATH"]).expanduser(), root, None
    for root in dict.fromkeys(roots):
        for manifest in (root / "idf-env.json", root / "tools/eim_idf.json", root / "eim_idf.json"):
            try:
                data = json.loads(manifest.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                continue
            records = data.get("idfInstalled") if isinstance(data, dict) else None
            if isinstance(records, dict):
                records = list(records.values())
            if not isinstance(records, list):
                continue
            for item in records:
                if not isinstance(item, dict) or item.get("status", "finished") != "finished":
                    continue
                idf, tools = item.get("path"), item.get("idfToolsPath", str(root))
                if not all(isinstance(x, str) and Path(x).is_absolute() for x in (idf, tools)):
                    continue
                python = item.get("python")
                yield Path(idf), Path(tools), Path(python) if isinstance(python, str) and python else None
        for suffix in (f"esp-idf-v{VERSION}", "esp-idf"):
            yield home / "esp" / suffix, root, None
        yield root / f"v{VERSION}/esp-idf", root / "tools", None
        yield root / f"frameworks/esp-idf-v{VERSION}", root, None


def _python(tools):
    yield tools / f"python/v{VERSION}/venv" / PYTHON
    for venv in sorted((tools / "python_env").glob(f"idf{SERIES}_py*_env"), reverse=True):
        yield venv / PYTHON


def _run(cmd, env):
    # Never treat a script or executable inside a downloaded project as an installed tool.
    paths = cmd[:1] if cmd[1].startswith("-") else cmd[:2]
    for part in paths:
        path = Path(part)
        if not path.is_absolute() or path.resolve().is_relative_to(ROOT):
            raise ValueError("请使用仓库外可信的 ESP-IDF 工具绝对路径")
    try:
        return subprocess.check_output(cmd, cwd=env["IDF_PATH"], env=env, text=True, errors="replace",
                                       stderr=subprocess.STDOUT, timeout=30)
    except PermissionError as exc:
        raise ValueError(f"没有权限运行 {cmd[0]}，请核对工具权限") from exc
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"{Path(cmd[0]).name} {' '.join(cmd[1:])} 执行失败，请检查工具及 Python 依赖") from exc


def _activate(idf, tools, python):
    # Use the same machine-readable export as ESP-IDF 6.x's own activate.py.
    env = os.environ.copy()
    env.pop("IDF_DEACTIVATE_FILE_PATH", None)
    env.update(IDF_PATH=str(idf), IDF_TOOLS_PATH=str(tools),
               IDF_PYTHON_ENV_PATH=str(python.parent.parent), PYTHONDONTWRITEBYTECODE="1")
    env["PATH"] = os.pathsep.join((str(python.parent), env.get("PATH", "")))
    # CMake and Ninja can be shared across ESP-IDF installations on the same host.
    for root in dict.fromkeys([tools, Path.home() / ".espressif"]):
        for pattern in ("cmake/*/CMake.app/Contents/bin", "cmake/*/bin", "ninja/*"):
            for folder in sorted((root / "tools").glob(pattern), reverse=True):
                if folder.is_dir():
                    env["PATH"] += os.pathsep + str(folder)
    with tempfile.TemporaryDirectory() as temp:
        result = _run([str(python), str(idf / "tools/idf_tools.py"), "export", "--format", "key-value"],
                      dict(env, TMPDIR=temp, TEMP=temp, TMP=temp))
    for line in result.splitlines():
        key, _, value = line.partition("=")
        if key == "PATH":
            env[key] = value.replace("%PATH%", env[key]).replace("$PATH", env[key])
        elif key in ("ESP_IDF_VERSION", "ESP_ROM_ELF_DIR", "OPENOCD_SCRIPTS"):
            env[key] = value
    return env


def _verify(python, env):
    cmd = [str(python), str(Path(env["IDF_PATH"]) / "tools/idf.py")]
    if not Path(cmd[1]).is_file():
        raise ValueError("IDF_PATH 无效，找不到 tools/idf.py")
    output = _run(cmd + ["--version"], env)
    if not re.search(r"ESP-IDF v" + re.escape(VERSION) + r"(?:-dirty)?(?:\s|$)", output):
        raise ValueError(f"版本不符，需要 ESP-IDF {VERSION}")
    for tool in ("xtensa-esp32s3-elf-gcc", "cmake", "ninja"):
        exe = shutil.which(tool, path=env.get("PATH", ""))
        if not exe:
            raise ValueError(f"未找到 {tool}，请复核 ESP32-S3 工具链")
        version = re.search(r"(\d+)\.(\d+)", _run([exe, "--version"], env))
        if not version:
            raise ValueError(f"{tool} 版本检查失败")
        if tool == "cmake" and tuple(map(int, version.groups())) < (3, 22):
            raise ValueError("ESP-IDF 需要 CMake 3.22 或更新版本")
    return cmd, env


def resolve_idf(*, activate=True):
    """Return ([python, idf.py], child_env). No downloads or host config changes."""
    try:
        return _resolve(activate)
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"无法读取 ESP-IDF，请核对安装路径及权限。{exc}") from exc


def _resolve(activate):
    if os.getenv("AICOOKIE_LITE"):
        # Keep workshop builds inside the verified, pinned kit.
        env = os.environ.copy()
        env.pop("CC", None)
        return _verify(Path(sys.executable), env)
    errors = []
    if os.environ.get("IDF_PATH"):
        venv = os.environ.get("IDF_PYTHON_ENV_PATH")
        python = Path(venv) / PYTHON if venv else Path(sys.executable)
        try:
            return _verify(python, os.environ.copy())
        except ValueError as exc:
            errors.append(str(exc))
    found = False
    for idf, tools, python in dict.fromkeys(_installations()):
        if not idf.is_absolute() or not tools.is_absolute() or not (idf / "tools/idf.py").is_file():
            continue
        found = True
        try:
            spec = (idf / "tools/cmake/version.cmake").read_text(encoding="utf-8")
        except PermissionError:
            errors.append(f"无权读取 {idf}，请复核目录权限")
            continue
        except (OSError, UnicodeError):
            continue
        version = ".".join(re.findall(r"set\(IDF_VERSION_(?:MAJOR|MINOR|PATCH) (\d+)\)", spec))
        if version != VERSION:
            continue
        if not activate:
            reason = errors[0] if errors else "当前终端未激活"
            raise ValueError(f"{reason}。找到 {idf}，可用 doctor --activate 复核")
        candidates = [python] if python else list(_python(tools))
        if str(idf) == os.getenv("IDF_PATH") and os.getenv("IDF_PYTHON_ENV_PATH"):
            candidates.insert(0, Path(os.environ["IDF_PYTHON_ENV_PATH"]) / PYTHON)
        for candidate in dict.fromkeys(candidates):
            if not candidate.is_absolute() or not candidate.is_file():
                continue
            try:
                return _verify(candidate, _activate(idf, tools, candidate))
            except ValueError as exc:
                errors.append(str(exc))
        errors.append(f"找到 {idf}，请检查 IDF_TOOLS_PATH 和配套 Python 环境")
    reason = errors[0] if errors else ("已有安装版本不符或不完整" if found else "常用目录未找到 ESP-IDF")
    raise ValueError(f"{reason}。请先激活 ESP-IDF {VERSION} 终端，缺失时按环境指南准备 ESP32-S3 工具链")
