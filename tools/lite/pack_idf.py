"""Build workshop's offline ESP-IDF snapshot from a clean local v6.0.1 checkout."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

COMMIT = '8c19b156084a0753687347cca1f5355782893533'


def exclude(root):
    def skip(base, names):
        path = Path(base).relative_to(root)
        drop = set(names) & {'.git', '.DS_Store', '__pycache__', '.gitlab', '.github',
                             'docs', 'examples', 'test_apps', 'host_test', 'test', 'tests', 'test_app', 'doxygen'}
        if not path.parts:
            drop.update(set(names) - {'components', 'tools', 'Kconfig', 'CMakeLists.txt',
                                      'LICENSE', 'sdkconfig.rename', 'README.md', '.gitmodules'})
        if path == Path('components'):
            drop.update({'openthread', 'cmock'})
        if path.as_posix() in ('components/soc', 'components/esp_wifi/lib', 'components/esp_phy/lib'):
            drop.update(n for n in names if n.startswith('esp32') and n != 'esp32s3')
        return drop
    return skip


def snapshot(src, out, lvgl, codec, constraints):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(src), *args], text=True).strip()
    if git('rev-parse', 'HEAD') != COMMIT or git('status', '--porcelain', '--untracked-files=no'):
        raise ValueError('Use a clean ESP-IDF 6.0.1 including submodules')
    expected = ('06ab819c264c4309f6969f07054f6839fd52003f7d4a0b0b22bc43060507f358',
                '8d6eb3a93b3de9e5363f9f637c4947469003bbc644066149556081d6dc920dc6')
    for path, digest in zip((lvgl, codec), expected):
        if hashlib.sha256((path / 'CHECKSUMS.json').read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected component {path.name}')
    dest = out / 'idf'
    shutil.copytree(src, dest, ignore=exclude(src))
    (dest / 'version.txt').write_text('v6.0.1\n', encoding='ascii')
    # An archive has no .git. Avoid probing /usr/bin/git (Xcode prompt on clean Macs).
    actions = dest / 'tools/idf_py_actions/tools.py'
    value = actions.read_text(encoding='utf-8')
    start = value.index('    #  Try to get version from git:', value.index('def idf_version('))
    end = value.index('    return version', start) + len('    return version')
    actions.write_text(value[:start] + '    # Workshop archive: version comes from the SDK.\n'
                       '    return _idf_version_from_cmake()' + value[end:], encoding='utf-8')
    cmake = dest / 'tools/cmake/idf.cmake'
    cmake.write_text('# Workshop archive has no submodules to initialize.\n'
                     'set(CMAKE_DISABLE_FIND_PACKAGE_Git TRUE)\n' + cmake.read_text(encoding='utf-8'), encoding='utf-8')
    lv = dest / 'components/lvgl'
    lv.mkdir()
    for name in ('src', 'env_support/cmake'):
        shutil.copytree(lvgl / name, lv / name)
    for name in ('CMakeLists.txt', 'LICENCE.txt', 'Kconfig', 'lvgl.h', 'idf_component.yml'):
        shutil.copyfile(lvgl / name, lv / name)
    for name in ('demos', 'examples'):
        (lv / name).mkdir()
    shutil.copytree(codec, dest / 'components/esp_codec_dev', ignore=shutil.ignore_patterns(
        '.git', 'CHECKSUMS.json', 'test_apps', 'test', 'tests', 'examples', '.DS_Store'))
    shutil.copyfile(constraints, out / 'espidf.constraints.v6.0.txt')
    print('IDF', COMMIT, 'component checksums', *[hashlib.sha256((p / 'CHECKSUMS.json').read_bytes()).hexdigest()
                                                    for p in (lvgl, codec)], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('idf', 'lvgl', 'codec', 'constraints', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        snapshot(args.idf, root, args.lvgl, args.codec, args.constraints)
        with tarfile.open(args.output, 'w:xz', preset=2) as tar:
            for item in sorted(root.rglob('*')):
                if item.is_symlink() or not (item.is_file() or item.is_dir()):
                    raise ValueError(item)
                info = tar.gettarinfo(str(item), item.relative_to(root).as_posix())
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ''
                info.mode = 0o755 if item.is_dir() or info.mode & 0o111 else 0o644
                if item.is_file():
                    with item.open('rb') as f:
                        tar.addfile(info, f)
                else:
                    tar.addfile(info)


if __name__ == '__main__':
    main()
