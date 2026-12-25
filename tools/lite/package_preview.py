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
            archive.writestr(info, data, zipfile.ZIP_DEFLATED, compresslevel=9)


def assemble(out):
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name in FILES:
        path = ROOT / name
        if path.resolve() != path:
            raise ValueError(name)
        files[name] = path.read_bytes()
    version = files["iterations/PREVIEW_VERSION"].decode().strip()
    files["preview-module.json"] = json.dumps(dict(upstream=UPSTREAM, version=version)).encode()
    files["__main__.py"] = (HERE / "install.py").read_bytes()
    bundle = out / f"AICookie-Preview-v{version}.zip"
    write_zip(bundle, files)
    sha = hashlib.sha256(bundle.read_bytes()).hexdigest()
    parts = {bundle.name: bundle.read_bytes(), "WORKSHOP-PREVIEW.md": (ROOT / "WORKSHOP-PREVIEW.md").read_bytes()}
    for ext, fragment, anchor in (
            ("sh", "mac.inc", "check_module() {"),
            ("ps1", "windows.inc", "if ($action -eq 'bin') {")):
        base = (ROOT / ("start." + ext)).read_text(encoding="utf8")
        if base.count(anchor) != 1:
            raise ValueError("Review upstream launcher changes before repackaging")
        body = (HERE / fragment).read_text(encoding="utf8").replace("@ZIP@", bundle.name).replace(
            "@HASH@", sha).replace("@VERSION@", version)
        name = "start-preview." + ext
        base = base.replace("start." + ext, name).replace(anchor, body + anchor)
        base = base.replace("Copy this one file to the activity folder.", "Keep the preview ZIP beside this launcher.")
        if ext == "ps1":
            base = base.replace("$sessionPaths = @{", "$sessionPaths = @{\n    PYTHONDONTWRITEBYTECODE = '1'")
            base = base.replace("# AICookie Workshop for WorkBuddy", "# AICookie Workshop for WorkBuddy\nRead WORKSHOP-PREVIEW.md for preview services and saves. Services are host-only.")
        else:
            base = base.replace("# AICookie 活动工作区", "# AICookie 活动工作区\n联网与小存档只在电脑试玩。先读 WORKSHOP-PREVIEW.md。")
        parts[name] = base.encode("utf8")
    for name, data in parts.items():
        if name != bundle.name:
            with (out / name).open("xb") as handle:
                handle.write(data)
    parts["PREVIEW-SHA256.txt"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(parts.items())).encode()
    result = out / f"Workshop-Preview-v{version}-candidate.zip"
    write_zip(result, parts)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    print(assemble(p.parse_args().output))
