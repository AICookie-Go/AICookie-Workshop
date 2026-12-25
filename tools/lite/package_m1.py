"""Package only reviewed build inputs. Never copy a developer's workspace or toolchain."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = "AICookie-Go/AICookie-Demoday@5cd4a17c2e5a4c6274dc80bd20c0c6a723e832f7"
FILES = """
LICENSE project.json iterations/VERSION
tools/idf_env.py tools/verify_firmware.py tools/module_versions.py tools/workshop_bin.py
tools/m1_play/VERSION tools/m1_play/flow.py tools/m1_play/kit.py tools/m1_play/performance.py
tools/m1_play/open/play.h tools/m1_play/open/game0_main.c tools/m1_play/src/sound.c
main/play_runtime/VERSION main/play_runtime/key_policy.h main/play_runtime/media_read.h
main/play_runtime/pcm_queue.h main/play_runtime/rgb565.h
sdk/m1/VERSION sdk/m1/kit.json sdk/m1/partitions.csv sdk/m1/game0/sdkconfig.defaults
sdk/m1/audio/CMakeLists.txt sdk/m1/audio/m1_audio.c sdk/m1/audio/m1_audio.h
sdk/m1/game_sdk/CMakeLists.txt sdk/m1/game_sdk/board_pins.h sdk/m1/game_sdk/launcher_config.h
""".split()
FILES += [f"sdk/m1/game_sdk/{unit}.{ext}" for ext in ("c", "h") for unit in
          ("game_display", "game_keys", "launcher_lcd", "launcher_boot", "launcher_battery", "launcher_eeprom")]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def package(folder):
    entries = {}
    for name in FILES:
        path = ROOT / ("iterations/M1_VERSION" if name == "iterations/VERSION" else name)
        if path.resolve() != path:
            raise ValueError(f"Unexpected link at {name}")
        entries[name] = path.read_bytes()
    version = entries["iterations/VERSION"].decode("ascii").strip()
    info = dict(version=version, upstream=UPSTREAM, files={k: sha(v) for k, v in entries.items()})
    entries["module.json"] = (json.dumps(info, sort_keys=True, indent=2) + "\n").encode("ascii")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"AICookie-M1-v{version}.zip"
    with zipfile.ZipFile(target, "w") as archive:
        for name, content in sorted(entries.items()):
            meta = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            meta.create_system = 3
            meta.external_attr = 0o100644 << 16
            archive.writestr(meta, content, zipfile.ZIP_DEFLATED, compresslevel=9)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    target = package(parser.parse_args().output)
    print(sha(target.read_bytes()), target)
    with zipfile.ZipFile(target) as archive:
        for item in ("tools/workshop_bin.py", "module.json"):
            print(sha(archive.read(item)), item)
