#!/bin/bash
# No system Python, Git, shell profile or package manager required.
set -eu
umask 077
cd "$(dirname "$0")/.."
if [ "$(uname -s)-$(uname -m)" != Darwin-arm64 ]; then
    echo '需要 Apple 芯片 Mac 原生终端。Windows x64 请运行 tools/workshop.ps1。' >&2
    exit 2
fi
case "${1:-}" in
    setup|doctor|run) ;;
    *) echo '用法  bash tools/workshop.sh setup | doctor | run 脚本 [参数...]' >&2; exit 2 ;;
esac
key=$(/usr/bin/shasum -a 256 tools/lite/manifest.json | cut -c1-12)
base="${AICOOKIE_WORKSHOP_HOME:-$HOME/.aicookie/workshop}"
case "$base" in /*) ;; *) echo 'AICOOKIE_WORKSHOP_HOME 必须为绝对路径' >&2; exit 2;; esac
if [[ "$base" == *" "* ]] || LC_ALL=C /usr/bin/grep -q '[^!-~]' <<< "$base"; then
    echo '请先在当前终端把 AICOOKIE_WORKSHOP_HOME 设为有写权限的英文无空格短路径。' >&2
    exit 2
fi
kit="$base/$key"
py="$kit/python/bin/python3"
if [ ! -x "$py" ]; then
    if [ "$1" != setup ]; then echo '尚未安装，请先执行 bash tools/workshop.sh setup' >&2; exit 2; fi
    src=sdk/lite/payload/python-macos-arm64.tar.gz
    [ -f "$src" ] || { echo "缺少 ${src}，请领取 macos-arm64 活动 ZIP，源码快照不含工具。" >&2; exit 2; }
    hash=7089d127a9933d860b3e4ae704234c664d2713825f27c0c6b89dd399adabbdf6
    [ "$(/usr/bin/shasum -a 256 "$src" | cut -c1-64)" = "$hash" ] || { echo "校验失败 $src" >&2; exit 2; }
    mkdir -p "$base"
    tmp=$(mktemp -d "$base/.bootstrap.XXXXXXXX")
    trap 'rm -rf -- "$tmp"' EXIT
    /usr/bin/tar -xzf "$src" -C "$tmp"
    [ -x "$tmp/python/bin/python3" ] || exit 2
    mkdir "$kit" || { echo "目录已存在，请检查是否有安装任务或更换 AICOOKIE_WORKSHOP_HOME" >&2; exit 2; }
    mv "$tmp/python" "$kit/"
fi
exec "$py" -I -B -X utf8 tools/lite/workshop.py "$kit" "$@"
