# M1 构建依赖

两个锁文件仅供 CPython 3.11。按 ESP-IDF v6.0.1 的 `tools/requirements/requirements.core.txt` 和本机已验证的 v6.0 约束与依赖版本选择，Windows 额外提供 colorama。两端均含 CMake 3.30.2、Ninja 1.13.0。PyPI 未发布 Ninja 1.12 系列轮子。交叉准备 Windows 文件只检查包元数据、平台标签与哈希，Windows 实际执行需单独验收。

## 维护者复现

从仓库根执行。将缓存和输出放在仓库外。已在 macOS ARM64 上用 Python 3.10.20、pip 26.3 制包。需要 Python 自带 venv、lzma 和系统 curl。

```sh
python -m pip --version
python tools/lite/prepare_wheels.py all --cache ../wheel-cache --out ../payload
python tools/lite/prepare_wheels.py all --cache ../wheel-cache --out ../verification --offline
```

`sources-*.json` 记录 PyPI 每个源文件的下载地址和 SHA-256，`requirements-*.txt` 锁定最终 wheel 版本与 SHA-256。esptool 5.7.0 在 PyPI 仅提供源码，脚本在临时环境以固定时间戳、setuptools 84.2.1 离线生成通用 wheel，再核对产物哈希。生成环境或压缩库变化可能造成差异，校验失败时检查输入和工具版本。请保留第三方许可和相应源文件，正式分发前复核。

## 本机离线使用

解压相应平台的 `wheels-*.tar.xz` 后，在与系统隔离的 CPython 3.11 环境中运行以下命令。内附的 `wheels/requirements.txt` 与仓库对应平台锁文件内容一致。

```sh
python -m pip install --no-index --find-links wheels --require-hashes -r wheels/requirements.txt
python -m pip check
```

仅为构建子进程设置 PATH。优先放入 CMake 原生程序所在目录，再放入 Python 脚本目录。可用 Python 的 `sysconfig.get_path("purelib")` 与 `sysconfig.get_path("scripts")` 定位。

| 平台 | CMake | Ninja |
| --- | --- | --- |
| macOS ARM64 | lib/python3.11/site-packages/cmake/data/bin/cmake | bin/ninja |
| Windows x64 | Lib/site-packages/cmake/data/bin/cmake.exe | Scripts/ninja.exe |
