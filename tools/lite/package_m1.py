"""Package only reviewed build inputs. Never copy a developer's workspace or toolchain."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
if __package__:
    from ..check_m1_sdk import verify
else:
    sys.path.insert(0, str(ROOT / "tools"))
    from check_m1_sdk import verify

# The 0.6.0 launcher pins the original module.json, including its tooling origin.
RELEASE_060 = "1a97b1c595ba7ce70b58449f8305a01f66d701f016cbbe1195e6be889c4d8890"
TOOLING_UPSTREAM = "AICookie-Go/AICookie-Demoday@89374ee76ed6fe202b7769445d279f1bbfda9935"
FILES = """
LICENSE project.json iterations/VERSION
tools/idf_env.py tools/verify_firmware.py tools/module_versions.py tools/workshop_bin.py
tools/m1_play/VERSION tools/m1_play/flow.py tools/m1_play/kit.py tools/m1_play/performance.py
tools/m1_play/open/play.h tools/m1_play/open/game0_main.c tools/m1_play/src/sound.c
main/play_runtime/VERSION main/play_runtime/key_policy.h main/play_runtime/media_read.h
main/play_runtime/pcm_queue.h main/play_runtime/rgb565.h
""".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_zip(target, entries):
    # Stable bytes for the two native launchers, independent of the host zlib version.
    with zipfile.ZipFile(target, "x") as archive:
        for name, content in sorted(entries.items()):
            meta = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            meta.create_system = 3
            meta.external_attr = 0o100644 << 16
            archive.writestr(meta, content, zipfile.ZIP_STORED)
    return target


def package(folder):
    lock = verify(ROOT)
    entries = {}
    for name in FILES + ["sdk/m1/" + rel for rel in lock["sha256"]]:
        path = ROOT / ("iterations/M1_VERSION" if name == "iterations/VERSION" else name)
        if path.resolve() != path:
            raise ValueError(f"Unexpected link at {name}")
        entries[name] = path.read_bytes()
    version = entries["iterations/VERSION"].decode("ascii").strip()
    if (not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version)
            or tuple(map(int, version.split("."))) < (0, 6, 0)):
        raise ValueError("Unsupported M1 module version")
    hashes = {k: sha(v) for k, v in entries.items()}
    if any(hashes["sdk/m1/" + k] != v for k, v in lock["sha256"].items()):
        raise ValueError("SDK changed during packaging")
    info = dict(version=version, files=hashes)
    if version == "0.6.0":
        info["upstream"] = TOOLING_UPSTREAM
    else:
        info["tooling_upstream"] = TOOLING_UPSTREAM
        info["sdk"] = {k: lock[k] for k in ("repository", "tag", "commit", "game_sdk")}
    entries["module.json"] = (json.dumps(info, sort_keys=True, indent=2) + "\n").encode("ascii")
    if version == "0.6.0" and sha(entries["module.json"]) != RELEASE_060:
        raise ValueError("Published M1 v0.6.0 inputs changed. Bump iterations/M1_VERSION and review launcher pins.")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"AICookie-M1-v{version}.zip"
    return write_zip(target, entries)


def offline(module):
    """Keep both native launchers beside the module, separate from older activity scripts."""
    with zipfile.ZipFile(module) as z:
        version = json.loads(z.read("module.json"))["version"]
        pins = [sha(z.read(name)) for name in ("module.json", "tools/workshop_bin.py")]
    parts = {module.name: module.read_bytes(), "M1-BUILD.md": (ROOT / "M1-BUILD.md").read_bytes()}
    pins.append(sha(parts[module.name]))
    for ext in ("sh", "ps1"):
        script = (ROOT / f"start.{ext}").read_bytes()
        if not all(pin.encode() in script for pin in pins):
            raise ValueError(f"Review and pin {module.name} in start.{ext} before bundling")
        parts["start-" + version.replace(".", "") + "." + ext] = script
    parts["M1-SHA256.txt"] = "".join(
        f"{sha(data)}  {name}\n" for name, data in sorted(parts.items())).encode("ascii")
    target = module.with_name(f"Workshop-M1-v{version}-offline.zip")
    return write_zip(target, parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--offline", action="store_true", help="also bundle both pinned launchers")
    args = parser.parse_args()
    target = package(args.output)
    print(sha(target.read_bytes()), target)
    with zipfile.ZipFile(target) as archive:
        for item in ("tools/workshop_bin.py", "module.json"):
            print(sha(archive.read(item)), item)
    if args.offline:
        bundle = offline(target)
        print(sha(bundle.read_bytes()), bundle)
