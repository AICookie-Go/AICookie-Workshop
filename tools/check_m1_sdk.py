"""Offline check for the M1 Game SDK. Maintained by AICookie-M1-Firmware."""
import hashlib
import json
from pathlib import Path
import re

REPOSITORY = "AICookie-Go/AICookie-M1-Firmware"
TAG = "game-sdk-v"
FILES = (
    "VERSION", "kit.json", "partitions.csv", "partitions-1.1.csv",
    "audio/CMakeLists.txt", "audio/m1_audio.c", "audio/m1_audio.h",
    "game0/sdkconfig.defaults", "game_sdk/CMakeLists.txt",
    "game_sdk/board_pins.h", "game_sdk/launcher_config.h",
    "game_sdk/jd9853_ips.h", "game_sdk/jd9853_tn.h",
) + tuple(f"game_sdk/{name}.{ext}" for name in (
    "game_display", "game_keys", "launcher_battery", "launcher_boot",
    "launcher_eeprom", "launcher_lcd"
) for ext in ("c", "h"))
DOCS = {"README.md", "game0/README.md", "game_sdk/README.md", "audio/README.md"}


def require(ok, message):
    if not ok:
        raise ValueError("M1 SDK: " + message)


def regular(path):
    require(path.is_file() and path.resolve() == path and not path.is_symlink(),
            f"missing file or link: {path.name}")
    return path.read_bytes()


def read_files(root):
    base = root / "sdk/m1"
    require(base.resolve() == base and base.is_dir(), "invalid SDK directory")
    for path in base.rglob("*"):
        rel = path.relative_to(base).as_posix()
        require(not path.is_symlink(), "unexpected link: " + rel)
        if not path.is_dir() and path.name != ".DS_Store":
            require(rel in FILES or rel in DOCS, "unlisted SDK file: " + rel)
    return {name: regular(base / name) for name in sorted(FILES)}


def manifest(files):
    require(set(files) == set(FILES), "unexpected driver inventory")
    version = files["VERSION"].decode("ascii").strip()
    require(re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", version), "invalid VERSION")
    hashes = {k: hashlib.sha256(files[k]).hexdigest() for k in sorted(files)}
    return dict(schema=1, repository=REPOSITORY, tag=TAG + version, game_sdk=version, sha256=hashes)


def verify(root):
    root = Path(root).resolve()
    try:
        lock = json.loads(regular(root / "sdk/m1.lock.json"))
        expected = manifest(read_files(root))
        require(isinstance(lock, dict) and isinstance(lock.get("sha256"), dict), "invalid lock")
        require(re.fullmatch(r"[0-9a-f]{40}", str(lock.get("commit", ""))), "missing Firmware commit")
        for name, digest in expected["sha256"].items():
            require(lock["sha256"].get(name) == digest, f"file differs from lock: {name}")
        require(lock == dict(expected, commit=lock["commit"]), "version, source or path list differs")
        return lock
    except OSError as exc:
        raise ValueError(f"M1 SDK: {exc}") from exc


if __name__ == "__main__":
    try:
        verified = verify(Path(__file__).resolve().parents[1])
    except ValueError as exc:
        raise SystemExit(str(exc))
    print(f"PASS {verified['tag']} {verified['commit']} · {len(FILES)} files")
