"""Executed with isolated bundled Python from a launcher-verified, fixed ZIP."""
import os
from pathlib import Path
import stat
import sys
import tempfile
import zipfile


def regular(path, directory=False):
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if (not expected(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
            or (not directory and info.st_nlink != 1)):
        raise ValueError("活动扩展不允许链接或异常路径")


def prepare(archive, app, *, install=True):
    regular(app, True)
    with zipfile.ZipFile(archive) as z:
        version = z.read("iterations/PREVIEW_VERSION").decode().strip()
        dest = app / ("preview-v" + version + "-release")
        files = {name: z.read(name) for name in z.namelist() if name != "__main__.py"}
    if not dest.exists() and not dest.is_symlink():
        if not install:
            raise ValueError("缺少试玩扩展，请先执行 setup")
        with tempfile.TemporaryDirectory(dir=app) as stage:
            new = Path(stage) / "preview"
            for name, data in files.items():
                target = new / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            if os.path.lexists(dest):
                raise ValueError("扩展目录已存在，请重新检查")
            new.rename(dest)
    regular(dest, True)
    actual = set()
    for path in dest.rglob("*"):
        regular(path, path.is_dir())
        if path.is_file():
            rel = path.relative_to(dest).as_posix()
            if rel not in files or path.stat().st_size != len(files[rel]) or path.read_bytes() != files[rel]:
                raise ValueError("试玩扩展文件有变化，请保留原目录，重新领取相同版本")
            actual.add(rel)
    if actual != files.keys():
        raise ValueError("试玩扩展不完整")
    return dest


def main(archive, folder, action, source=""):
    app = Path(folder)
    dest = prepare(archive, app, install=action != "doctor")
    if action != "bin":
        return
    sys.path.insert(0, str(dest / "tools"))
    from play_features import uses_services
    name = Path(source)
    if (name.is_absolute() or name.drive or name.parent not in (Path("ideas"), Path("examples/original"))
            or name.suffix != ".c"):
        raise ValueError("只支持普通 ideas/ 或 examples/original/ 单文件出包")
    if name == Path("examples/original/connected.c") and not (app / name).exists():
        raise ValueError("联网示例仅限电脑试玩，不能生成 M1 BIN")
    for parent in name.parents:
        regular(app / parent, True)
    regular(app / name)
    if uses_services((app / name).read_bytes()):
        raise ValueError("play_services.h 的联网和存档仅支持电脑试玩。M1 模块未接入，已停止出包，原作保留。")


if __name__ == "__main__":
    try:
        main(*sys.argv)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        sys.exit(f"Workshop · {error}")
