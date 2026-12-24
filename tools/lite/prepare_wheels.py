#!/usr/bin/env python3
"""Rebuild the CPython 3.11 wheel payload from pinned PyPI artifacts.

Run on a packaging machine with Python, venv, pip >=22.3 and curl.
Windows artifacts are copied as bytes. Only the pure-Python esptool sdist
is built, in a fresh offline venv using the pinned setuptools wheel.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlparse
import venv

HERE = Path(__file__).resolve().parent
PLATFORMS = ("macos-arm64", "windows-x64")
SDIST = "esptool-5.7.0.tar.gz"
ESPT = "esptool-5.7.0-py3-none-any.whl"
SETUP = "setuptools-84.2.1-py3-none-any.whl"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify(path, expected):
    if path.is_symlink() or not path.is_file() or digest(path) != expected:
        raise ValueError(f"Missing or incorrect SHA-256 for {path.name}")


def source(record, cache, offline):
    parsed = urlparse(record["url"])
    filename = record["file"]
    original = SDIST if filename == ESPT else filename
    if (parsed.scheme != "https" or parsed.netloc != "files.pythonhosted.org"
            or parsed.path.split("/")[-1] != original
            or not re.fullmatch(r"[\w.+-]+\.whl", filename)):
        raise ValueError(f"Invalid PyPI artifact for {filename}")
    path = cache / original
    if not path.exists() and not offline:
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            partial = Path(tmp) / original
            subprocess.run(["curl", "-q", "-fsS", "--proto", "=https", "--retry", "3",
                            "--connect-timeout", "20", "--max-time", "600", "-o",
                            str(partial), record["url"]], check=True)
            verify(partial, record["sha256"])
            partial.replace(path)
    verify(path, record["sha256"])
    return path


def build_esptool(root, wheels, sdist):
    venv_dir = root / "build-env"
    venv.create(venv_dir, with_pip=False, symlinks=os.name != 'nt')
    python = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    env = dict(os.environ, PYTHONHASHSEED="0", SOURCE_DATE_EPOCH="1704067200",
               PYTHONDONTWRITEBYTECODE="1", PIP_CONFIG_FILE=os.devnull)
    pip = [sys.executable, "-I", "-m", "pip", "--isolated", "--python", str(python)]
    options = ["--no-deps", "--no-index", "--no-cache-dir", "--disable-pip-version-check"]
    subprocess.run(pip + ["install", *options, str(wheels / SETUP)], env=env, check=True)
    subprocess.run(pip + ["wheel", *options, "--no-build-isolation", "--wheel-dir",
                          str(wheels), str(sdist)], env=env, check=True)


def create(args, platform):
    lock = (HERE / f"requirements-{platform}.txt").read_bytes().replace(b"\r\n", b"\n")
    hashes = re.findall(r" --hash=sha256:([0-9a-f]{64})$", lock.decode("utf-8"), re.M)
    records = json.loads((HERE / f"sources-{platform}.json").read_text(encoding="utf-8"))
    if len(hashes) != len(records) or len({r["file"] for r in records}) != len(records):
        raise ValueError("Mismatched requirements and artifact count")
    with tempfile.TemporaryDirectory(dir=args.out) as tmp:
        root = Path(tmp)
        wheels = root / "wheels"
        wheels.mkdir()
        (wheels / "requirements.txt").write_bytes(lock)
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            paths = list(pool.map(lambda rec: source(rec, args.cache, args.offline), records))
        for record, path, expected in zip(records, paths, hashes):
            if record["file"] != ESPT:
                dest = wheels / record["file"]
                shutil.copyfile(path, dest)
                verify(dest, expected)
        build_esptool(root, wheels, args.cache / SDIST)
        for record, expected in zip(records, hashes):
            verify(wheels / record["file"], expected)
        if sorted(p.name for p in wheels.iterdir()) != sorted([r["file"] for r in records] + ["requirements.txt"]):
            raise ValueError("Unexpected file in wheelhouse")
        archive = root / f"wheels-{platform}.tar.xz"
        with tarfile.open(archive, "w:xz", format=tarfile.GNU_FORMAT, preset=0) as tar:
            for path in sorted(wheels.iterdir()):
                info = tarfile.TarInfo("wheels/" + path.name)
                info.size = path.stat().st_size
                info.mode = 0o644
                with path.open("rb") as src:
                    tar.addfile(info, src)
        final = args.out / archive.name
        if final.exists():
            verify(final, digest(archive))
        else:
            archive.replace(final)
        print(f"{digest(final)}  {final}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=(*PLATFORMS, "all"))
    parser.add_argument("--cache", type=Path, required=True, help="Verified download cache")
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    parser.add_argument("--offline", action="store_true", help="Read only from the cache")
    args = parser.parse_args()
    for path in (args.cache, args.out):
        path.mkdir(exist_ok=True, parents=True)
    for target in PLATFORMS if args.platform == "all" else [args.platform]:
        create(args, target)


if __name__ == "__main__":
    main()
