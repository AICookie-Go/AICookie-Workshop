#!/bin/bash
# Single-file WorkBuddy bootstrap. Copy only this file into the selected local folder.
set -euo pipefail
umask 077
fail() { printf '%s\n' "$*" >&2; exit 2; }
cd -P "$(dirname "$0")"
root="$PWD"
repo=AICookie-Go/AICookie-Workshop
release=v0.2.0
archive="AICookie-Workshop-$release-macos-arm64.zip"
digest=82bf873b1831289929b1c297daa67591178a8b71522d162502f2dcac90076fef
app="$root/AICookie-Workshop"
home="$root/.aicookie"
action="${1:-setup}"
if [ "$#" -gt 0 ]; then shift; fi
case "$action" in
  setup|doctor) [ "$#" = 0 ] || fail 'setup 和 doctor 不接收额外参数。' ;;
  run) [ "$#" -gt 0 ] || fail '用法  bash start.sh run tools/creator.py list' ;;
  *) fail '用法  bash start.sh setup | doctor | run 脚本 [参数...]' ;;
esac
[ "$(uname -s)-$(uname -m)" = Darwin-arm64 ] || fail '此入口需要 Apple 芯片 Mac 原生终端。Windows x64 请用 start.ps1。'
if LC_ALL=C /usr/bin/grep -q '[^a-zA-Z0-9_./-]' <<< "$root"; then
    fail '请在 WorkBuddy 里选择短路径的英文文件夹，路径不要含中文、空格或特殊字符。已有作品请先保留。'
fi
[ "$root" != / ] && [ "$root" != "$HOME" ] || fail '请先选择独立的活动文件夹。'
[ ! -e "$root/tools/lite/manifest.json" ] || fail '请把 start.sh 单独保存到新的活动文件夹，在那里执行。'
for path in "$app" "$home" "$root/AGENTS.md" "$root/$archive"; do
    [ ! -L "$path" ] || fail "请勿使用软链接 $path"
done
if [ -e "$home" ]; then
    [ -f "$home/.workshop-home" ] && [ "$(cat "$home/.workshop-home")" = "$digest" ] ||
        fail '已有其他 .aicookie 目录，保留原目录并选择新的活动文件夹。'
fi
verify() {
    [ -f "$1" ] && [ ! -L "$1" ] && [ "$(/usr/bin/shasum -a 256 "$1" | cut -c1-64)" = "$2" ] ||
        fail "文件缺失或 SHA-256 校验失败，已停止。请重新领取同版文件 $(basename "$1")"
}
check_source() {
    [ ! -L "$1/tools" ] && [ ! -L "$1/tools/lite" ] || fail '工具路径异常。'
    verify "$1/iterations/VERSION" 1f930dd1f133c1f97a94fe3acb8db34372cf4c01ffdb2b3ff4ca72f9494121e9
    verify "$1/tools/workshop.sh" 5a496ee3c6d26aa394534bda81af3eac346c0384d50e559e2ca3b60337d036c9
    verify "$1/tools/lite/manifest.json" 09967576cc9192910e36d77eda0b8f954e3c801b19f7a088b4ff4e5954149877
    verify "$1/tools/lite/workshop.py" 13623cf7dcbf91ce729b7822c9b2b71611fdb069a42197b5fdefed9033db67b3
    verify "$1/tools/idf_env.py" 574fdd0ee9c6385fa10e870c04807392b5e9b50760d3ff46e3df05daf4fc407e
    verify "$1/tools/verify_firmware.py" b477ef0f78a05c765660306dfb5bdbf903f93e5715bec688c51086296e62b67e
    verify "$1/tools/creator.py" e29c7d782e9e1e608f87940a6802c8e9cdb45ab208c754c9cf4f415ccb1b683f
    verify "$1/tools/host_cc.py" b2badc89e1223e1f465ed688ba5440732bb3a62acdf7a87ca6a8751f1b244f20
}
fetch() {
    local url="https://github.com/$repo/releases/download/$release/$archive" status
    printf '正在获取 Apple 芯片 Mac 活动包 %s …\n' "$release"
    status=$(/usr/bin/curl -q -fLsS --connect-timeout 15 --retry 2 --max-time 1800 \
        --proto '=https' --proto-redir '=https' -w '%{http_code}' -o "$stage/$archive" "$url") && return 0
    fail "下载未完成（HTTP $status）。请确认网络，或把组织者提供的 $archive 放在 start.sh 旁边后重试。无需提供密码或令牌。"
}
if [ ! -e "$app" ]; then
    [ "$action" = setup ] || fail '当前活动文件夹尚未准备，请先执行 bash start.sh setup。'
    free_kb=$(df -Pk "$root" | awk 'NR==2 {print $4}')
    [ "$free_kb" -ge 3670016 ] || fail '请先在活动文件夹所在磁盘预留 3.5 GiB 可用空间。'
    stage=$(mktemp -d "$root/.workshop-XXXXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    zip="$root/$archive"
    if [ ! -e "$zip" ]; then
        fetch
        zip="$stage/$archive"
    else
        echo "使用本地活动包 $archive"
    fi
    verify "$zip" "$digest"
    echo '活动包 SHA-256 通过，正在解压 …'
    /usr/bin/ditto -x -k "$zip" "$stage/content"
    extracted="$stage/content/AICookie-Workshop"
    check_source "$extracted"
    printf '%s\n' "$digest" > "$extracted/.workshop-verified"
    [ ! -e "$app" ] && [ ! -L "$app" ] || fail '已存在同名工程，停止安装。'
    mv "$extracted" "$app"
    rm -rf -- "$stage"
    trap - EXIT
else
    [ -f "$app/.workshop-verified" ] && [ "$(cat "$app/.workshop-verified")" = "$digest" ] ||
        fail '已有其他 AICookie-Workshop 工程，未覆盖。请用新的活动文件夹或打开原项目。'
    check_source "$app"
fi
if [ "$action" = setup ]; then
    if [ ! -e "$home" ]; then
        mkdir "$home"
        printf '%s\n' "$digest" > "$home/.workshop-home"
    fi
    if [ ! -e "$root/AGENTS.md" ]; then
        (set -C; cat > "$root/AGENTS.md" <<'GUIDE'
# AICookie 活动工作区

继续创作时保留当前文件夹。环境在 .aicookie/，游戏和用例在 AICookie-Workshop/ideas/。
先看已有作品。新作只创建新文件，续改只动指定作品。短命令均在本目录执行。
- 环境检查用 bash start.sh doctor。仅首次准备或修复时执行 bash start.sh setup。
- 列出作品用 bash start.sh run tools/creator.py list。
- 参考 AICookie-Workshop/AGENTS.md 和 AICookie-Workshop/skills/m1-create/SKILL.md 了解创作接口。
- 子目录文档和交接指令中的 bash tools/workshop.sh 或 python3 一律改用本目录的 bash start.sh 或 bash start.sh run。脚本参数相对于 AICookie-Workshop/。
- 修改后执行 bash start.sh run tools/creator.py check ideas/作品名.c，有同名用例时改用 test。
- 试玩用 bash start.sh run workbuddy.py ideas/作品名.c，换成实际英文文件名。
不要安装全局工具、上传文件、发布或刷机。删除整个目录前，提醒作者备份作品。
GUIDE
        )
    fi
fi
[ -d "$home" ] || fail '本地环境尚未准备，先执行 bash start.sh setup。'
for path in "$root/builds" "$home/cache" "$home/09967576cc91" "$home/09967576cc91/python" "$home/tmp" "$app/ideas"; do
    [ ! -L "$path" ] || fail "路径异常，已停止 $path"
done
if [ "$action" = setup ]; then
    mkdir -p "$home/tmp" "$app/ideas"
    printf '活动文件夹 %s\n本地环境 %s\n作品目录 %s/ideas\n' "$root" "$home" "$app"
fi
export TMPDIR="$home/tmp" TEMP="$home/tmp" TMP="$home/tmp"
export AICOOKIE_WORKSHOP_HOME="$home" M1_OUTPUT="$root/builds" XDG_CACHE_HOME="$home/cache"
/bin/bash "$app/tools/workshop.sh" "$action" "$@"
