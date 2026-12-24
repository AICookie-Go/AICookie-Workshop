"""Turn a committed revision plus verified offline artifacts into two workshop ZIPs."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def build(revision, src, output):
    prefix = "AICookie-Workshop/"
    data = subprocess.check_output(["git", "archive", "--format=zip", f"--prefix={prefix}", revision], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(data)) as files:
        manifest = json.loads(files.read(prefix + "tools/lite/manifest.json"))
        version = manifest["version"]
        if version != files.read(prefix + "iterations/VERSION").decode().strip():
            raise ValueError("Mismatched activity and SDK versions")
        if any(n.startswith((prefix + "ideas/", prefix + "sdk/lite/payload/")) for n in files.namelist()):
            raise ValueError("Refusing unexpected author files or tracked payloads")
    output.mkdir(parents=True, exist_ok=True)
    entries = []
    for platform, parts in manifest["platforms"].items():
        dest = output / f"AICookie-Workshop-v{version}-{platform}.zip"
        with dest.open("xb") as handle:
            handle.write(data)
        with zipfile.ZipFile(dest, "a", compression=zipfile.ZIP_STORED) as z:
            for item in parts.values():
                path = src / item["file"]
                if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
                    raise ValueError(f"Unexpected artifact {path.name}")
                info = zipfile.ZipInfo(prefix + "sdk/lite/payload/" + path.name, (2026, 12, 24, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                with path.open("rb") as f, z.open(info, "w") as out:
                    shutil.copyfileobj(f, out)
        with zipfile.ZipFile(dest) as z:
            if z.testzip() is not None or len(set(z.namelist())) != len(z.namelist()):
                raise ValueError(f"ZIP integrity error {dest}")
        entries.append(f"{digest(dest)}  {dest.name}\n")
        print(entries[-1].strip(), dest.stat().st_size, flush=True)
    (output / "SHA256SUMS.txt").write_text("".join(entries), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--payload", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    build(args.revision, args.payload, args.output)
