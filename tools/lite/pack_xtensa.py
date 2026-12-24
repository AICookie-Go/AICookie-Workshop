"""Create an offline ESP32-S3 GCC payload from a verified local archive.

Usage: python3 tools/lite/pack_xtensa.py SOURCE_ARCHIVE --out PAYLOAD_DIR
Inputs are the two official Xtensa archives named below, or the verified Mac
research core. No downloads, installation, compiler execution or device I/O.
Limited to the Picolibc, non-LTO app profile. Keep the full toolchain for
other libc settings, other targets, ULP or debugging.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import posixpath
import tarfile
import tempfile
import zipfile


VERSION = "esp-15.2.0_20251204"
TOOLS = "https://github.com/espressif/esp-idf/blob/v6.0.1/tools/tools.json"
BASE = f"https://github.com/espressif/crosstool-NG/releases/download/{VERSION}/"
MAC = "macos-arm64"
WIN = "windows-x64"
UPSTREAM = {
    MAC: dict(
        url=BASE + "xtensa-esp-elf-15.2.0_20251204-aarch64-apple-darwin.tar.xz",
        sha256="68d3fb1e75c6bb1b88c6a2c74977abd51efd09b560a99149bafdcf403cb21941",
        bytes=171304492,
    ),
    WIN: dict(
        url=BASE + "xtensa-esp-elf-15.2.0_20251204-x86_64-w64-mingw32.zip",
        sha256="efa1e337b5f64239674bf755b767969cbba7f4e66fe7c6ab8d19b650f56012a9",
        bytes=408348988,
    ),
}
CORE_SHA = "2974123480c1fc0ae740ac4e5deedf9c7a6b69e4e3b4561344389fccc978efba"
PROBE_LIBS = {"libc.a", "libnosys.a", "libstdc++.a", "libm.a"}
GCC_DIR = "gcc/xtensa-esp-elf/15.2.0"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def keep(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
        raise ValueError(f"Unexpected path {name!r}")
    if {"esp32", "esp32s2"} & set(path.parts):
        return False
    if path.name.removesuffix(".exe") in {
        "lto1", "lto-wrapper", "xtensa-esp-elf-lto-dump",
        "xtensa_esp32.so", "xtensa_esp32s2.so", "xtensa_esp8266.so",
    }:
        return False
    if path.parent == PurePosixPath("bin"):
        # Windows also ships runtime DLLs beside the compiler drivers.
        return path.name.startswith(("xtensa-esp32s3-elf-", "xtensa-esp-elf-")) or (
            path.suffix.lower() in {".dll", ".bat", ".cmd"}
        )
    if path.suffix == ".a":
        # Keep both S3 Picolibc variants. CMake also probes the four Newlib
        # archives before the project supplies its Picolibc compiler flags.
        if path.parent == PurePosixPath("picolibc/xtensa-esp-elf/lib"):
            return False
        if name.startswith("xtensa-esp-elf/lib/"):
            return str(path.parent) == "xtensa-esp-elf/lib/esp32s3" and path.name in PROBE_LIBS
    return True


def read_mac(source, research_core):
    # The official tar has hard links, the derived core has relative symlinks.
    # Materialise only their data. No archive entry is extracted to the host.
    root = "kit/xtensa/" if research_core else "xtensa-esp-elf/"
    files, aliases = {}, {}
    with tarfile.open(source, "r|xz") as archive:
        for item in archive:
            if not item.name.startswith(root) or item.isdir():
                continue
            name = item.name[len(root):]
            # Newlib libc.a may be stored as a hard link to libg.a.
            if not keep(name) and name != "xtensa-esp-elf/lib/esp32s3/libg.a":
                continue
            if item.isreg():
                files[name] = archive.extractfile(item).read(), bool(item.mode & 0o111)
            elif item.issym():
                aliases[name] = posixpath.normpath(posixpath.join(posixpath.dirname(name), item.linkname))
            elif item.islnk():
                aliases[name] = item.linkname.removeprefix(root)
            else:
                raise ValueError(f"Unexpected archive entry {name}")
    for name, target in aliases.items():
        files[name] = files[target]
    return {k: v for k, v in files.items() if keep(k)}


def read_windows(source):
    files = {}
    with zipfile.ZipFile(source) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            if not item.filename.startswith("xtensa-esp-elf/"):
                raise ValueError(f"Unexpected archive entry {item.filename}")
            name = item.filename.removeprefix("xtensa-esp-elf/")
            if keep(name):
                files[name] = archive.read(item), name.lower().endswith((".exe", ".bat", ".cmd", ".dll", ".so"))
    return files


def check(files, platform):
    ext = ".exe" if platform == WIN else ""
    required = {"lib/xtensa_esp32s3.so", "package.json", "xtensa-esp-elf/lib/picolibc.specs",
                f"lib/{GCC_DIR}/esp32s3/libgcc.a", "picolibc/xtensa-esp-elf/lib/esp32s3/libc.a"}
    required.update("xtensa-esp-elf/lib/esp32s3/" + f for f in PROBE_LIBS)
    required.update(f"libexec/{GCC_DIR}/{tool}{ext}" for tool in ("cc1", "cc1plus", "collect2"))
    for prefix in ("xtensa-esp-elf-", "xtensa-esp32s3-elf-"):
        required.update(f"bin/{prefix}{tool}{ext}" for tool in
                        ("gcc", "g++", "as", "ar", "ranlib", "nm", "ld", "objcopy", "objdump", "size"))
    if platform == WIN:
        required.update(("bin/libgcc_s_seh-1.dll", "bin/libstdc++-6.dll"))
    missing = sorted(k for k in required if k not in files or not files[k][0])
    if missing:
        raise ValueError(f"Missing required files {missing}")
    licenses = sorted({name.split("/")[2] for name in files if name.startswith("share/licenses/")})
    if not {"gcc", "binutils", "picolibc", "newlib"}.issubset(licenses):
        raise ValueError("Missing upstream licenses")
    return licenses


def write_archive(files, output):
    # Stable paths, order, timestamps, ownership and modes. No symlink privileges required.
    with tarfile.open(output, "w:xz", preset=5, format=tarfile.PAX_FORMAT) as archive:
        folders = {str(parent) for name in files for parent in PurePosixPath("xtensa", name).parents}
        for name in sorted(folders - {"."}):
            info = tarfile.TarInfo(name)
            info.type, info.mode = tarfile.DIRTYPE, 0o755
            archive.addfile(info)
        for name, (content, executable) in sorted(files.items()):
            info = tarfile.TarInfo("xtensa/" + name)
            info.size, info.mode = len(content), 0o755 if executable else 0o644
            archive.addfile(info, io.BytesIO(content))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source_sha = digest(args.source)
    platforms = {v["sha256"]: k for k, v in UPSTREAM.items()}
    platforms[CORE_SHA] = MAC
    if source_sha not in platforms:
        parser.error("Unrecognized input SHA-256. See pinned ESP-IDF v6.0.1 sources.")
    platform = platforms[source_sha]
    files = read_windows(args.source) if platform == WIN else read_mac(args.source, source_sha == CORE_SHA)
    licenses = check(files, platform)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"xtensa-{platform}"
    with tempfile.TemporaryDirectory(dir=args.out) as work:
        archive = Path(work) / (stem + ".tar.xz")
        write_archive(files, archive)
        result = dict(platform=platform, target="esp32s3", toolchain=VERSION,
                      tools_json=TOOLS, upstream=UPSTREAM[platform],
                      input_kind="research-core" if source_sha == CORE_SHA else "upstream",
                      input_sha256=source_sha, input_bytes=args.source.stat().st_size,
                      file=archive.name, bytes=archive.stat().st_size, sha256=digest(archive),
                      files=len(files), file_bytes=sum(len(v[0]) for v in files.values()),
                      license_directories=licenses, packer_sha256=digest(Path(__file__)))
        evidence = Path(work) / (stem + ".json")
        evidence.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        archive.replace(args.out / archive.name)
        evidence.replace(args.out / evidence.name)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
