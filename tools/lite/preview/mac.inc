if [ "$action" = run ] || [ "$action" = bin ]; then
    bundle="$root/@ZIP@"
    verify "$bundle" @HASH@
    py="$home/09967576cc91/python/bin/python3"
    [ -x "$py" ] && [ -f "$home/09967576cc91/probe.sha256" ] || fail '请先运行 bash start-preview.sh setup'
    export PYTHONDONTWRITEBYTECODE=1
    "$py" -I -B -X utf8 "$bundle" "$app" "$action" "$1"
    if [ "$action" = run ]; then
        case "$1" in
            tools/creator.py|workbuddy.py|tools/m1_play/check_services.py)
                set -- "preview-v@VERSION@/$1" "${@:2}" ;;
        esac
    fi
fi
