#!/usr/bin/env bash
# Backwards-compatible build + preview. Native Windows can call flow.py directly.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
args=(build)
if [[ ${1:-} == --build-only ]]; then
    shift
else
    args+=(--preview)
    if [[ ${M1_REUSE_TAB:-0} != 1 ]]; then args+=(--open); fi
fi
if [[ $# = 4 && $1 == --source && $3 == --hardware ]]; then
    args+=(--hardware "$4")
    set -- "$1" "$2"
fi
[[ $# = 2 ]] || { echo 'Usage: create.sh [--build-only] --source play.c --hardware ID OR create.sh "TITLE" "0011011010100101"' >&2; exit 2; }
if [[ "$1" == --source ]]; then
    args+=(--source "$2")
else
    args+=(--title "$1" --chart "$2")
fi
exec python3 "$here/flow.py" "${args[@]}"
