"""Build a local pair of launchers and a pinned host extension, without repacking IDF."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tools/lite/preview"
UPSTREAM = "Demoday@4f88c278f07598e2924202052fae3d04bd047cbe"
FILES = """
LICENSE iterations/PREVIEW_VERSION iterations/VERSION main/play_runtime/VERSION
sdk/m1/VERSION tools/m1_play/VERSION tools/module_versions.py
tools/host_cc.py tools/play_features.py tools/creator.py workbuddy.py
tools/m1_play/check_services.py tools/m1_play/open/play.h tools/m1_play/open/play_services.h
tools/m1_play/host/driver.c tools/m1_play/host/services.h tools/m1_play/host/services.py
tools/m1_play/host/index.html tools/m1_play/host/preview.js tools/m1_play/host/m1-front.png
examples/original/connected.c examples/original/connected.test.json
docs/development/services.md skills/play-services/SKILL.md
""".split()


def write_zip(path, entries):
    with zipfile.ZipFile(path, "x") as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 25, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, zipfile.ZIP_STORED)


def assemble(out):
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name in FILES:
        path = ROOT / name
        if path.resolve() != path:
            raise ValueError(name)
        files[name] = path.read_bytes()
    version = files["iterations/PREVIEW_VERSION"].decode().strip()
    # The published host ZIP includes these historical version files, but no M1 driver.
    # Keep its fingerprint stable when only the independent M1 build module changes.
    if version == "0.5.0":
        files["iterations/VERSION"] = b"0.5.0\n"
        files["sdk/m1/VERSION"] = b"0.1.0\n"
        files["tools/m1_play/VERSION"] = b"0.2.0\n"
    files["preview-module.json"] = json.dumps(dict(upstream=UPSTREAM, version=version)).encode()
    files["__main__.py"] = (HERE / "install.py").read_bytes()
    bundle = out / f"AICookie-Preview-v{version}-release.zip"
    write_zip(bundle, files)
    sha = hashlib.sha256(bundle.read_bytes()).hexdigest()
    parts = {bundle.name: bundle.read_bytes(), "WORKSHOP-PREVIEW.md": (ROOT / "WORKSHOP-PREVIEW.md").read_bytes()}
    for name in ("start.sh", "start.ps1"):
        script = (ROOT / name).read_bytes()
        if bundle.name.encode() not in script or sha.encode() not in script:
            raise ValueError(f"Review {bundle.name} and pin SHA-256 {sha} in {name} and START.md")
        parts[name] = script
    for name, data in parts.items():
        if name != bundle.name:
            with (out / name).open("xb") as handle:
                handle.write(data)
    parts["PREVIEW-SHA256.txt"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(parts.items())).encode()
    m1_version = (ROOT / "iterations/M1_VERSION").read_text(encoding="ascii").strip()
    result = out / f"Workshop-Preview-v{version}-entry-m1-v{m1_version}-offline.zip"
    write_zip(result, parts)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    print(assemble(p.parse_args().output))
