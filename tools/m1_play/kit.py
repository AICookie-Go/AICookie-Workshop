"""Check M1 inputs without changing the kit, installing packages or running a panel."""
import csv
import json
import os
from pathlib import Path
import re

SDK = Path(__file__).resolve().parents[2] / "sdk"
BUNDLED = (SDK / "m1").resolve()
DEFAULTS = {"kit": "m1", "panel": "preview/panel/s3_simulator.py", "runtime": "preview/emu"}
HEADERS = ("board_pins.h", "game_display.h", "game_keys.h", "launcher_lcd.h")
FLIGHT_HEADERS = ("game_profile.h", "launcher_battery.h", "launcher_boot.h", "launcher_config.h",
                  "launcher_eeprom.h", "launcher_imu.h", "launcher_log.h")
PANEL = ("launcher_s3_preview.py", "runtime_paths.py", "browser_app.py",
         "s3_simulator.html", "browser-transport.js")
ASSETS = ("emu-worker.js", "pkg/esp_emu.js", "pkg/esp_emu_bg.wasm", "vendor/esp_cosim_pb.js",
          "boot/bootloader.bin", "boot/partition-table.bin")


def locate(name, override=None):
    if override is not None:
        return override.expanduser().resolve()
    key = "M1_" + name.upper()
    value = os.environ.get(key)
    if value:
        path = Path(value).expanduser()
        if not path.is_absolute():
            raise ValueError(f"{key} 覆盖值需要绝对路径，或清除该覆盖以使用仓库内套件")
        return path.resolve()
    return (SDK / DEFAULTS[name]).resolve()


def stage_display(source):
    """Validate and transform only a known layout, in memory. Never modify the SDK."""
    if source.count("void game_display_flush_rect(") != 1:
        raise ValueError("game_display.c 缺少兼容的 game_display_flush_rect 实现")
    if "static void pack_pixels(" in source:
        start = source.index("static void pack_pixels(")
        end = source.index("\n}", start) + 2
        source = source[:start] + source[end:]
        source = source.replace("pack_pixels(", "play_pack_rgb565_be(")
    else:
        source = source.replace("memcpy(staging, cursor, chunk);",
                                "play_pack_rgb565_be(staging, (const uint16_t *)cursor, chunk / 2);")
        source = source.replace("memcpy(staging + i * row_bytes, src, row_bytes);",
                                "play_pack_rgb565_be(staging + i * row_bytes, src, w);")
    full, partial = source.split("void game_display_flush_rect(")
    if any(part.count("play_pack_rgb565_be(") != 1 for part in (full, partial)):
        raise ValueError("整屏或局部 staging 布局不兼容，请核对 SDK 的 RGB565 转换方式")
    return '#include "rgb565.h"\n' + source


def slot_limit(path):
    slots = {}
    for row in csv.reader(path.read_text(encoding="utf-8-sig").splitlines()):
        if len(row) < 5 or row[0].strip().startswith("#"):
            continue
        name, kind, subtype, _, size = [v.strip() for v in row[:5]]
        if kind != "app" or not re.fullmatch("ota_[0-3]", subtype):
            continue
        if subtype in slots or name != "game_" + subtype[-1]:
            raise ValueError("需要 game_0…game_3 对应 ota_0…ota_3，槽位不可重复")
        unit = size[-1:].upper()
        scale = {"K": 1024, "M": 1048576}.get(unit, 1)
        slots[subtype] = int(size[:-1] if scale > 1 else size, 0) * scale
    if len(slots) != 4 or min(slots.values()) <= 0:
        raise ValueError("partitions.csv 缺少有效的四个 M1 应用槽位")
    return min(slots.values())


def nonempty(path):
    return path.is_file() and path.stat().st_size > 0


def check_headers(sdk, headers):
    for header in headers:
        if not any(nonempty(folder / header) for folder in (sdk, sdk / "include")):
            raise FileNotFoundError(f"game_sdk 缺少有效的 {header}")


def require_files(root, files):
    missing = [str(name) for name in files
               if not nonempty(root / name)]
    if missing:
        raise FileNotFoundError("缺少或文件为空 " + "、".join(missing))


def manifest(path):
    """Read the board contract. A partial bundled SDK cannot become a legacy kit."""
    if path.resolve() != BUNDLED and not (path / "kit.json").exists() and not (path / "audio/m1_audio.h").exists():
        return None
    require_files(path, ["VERSION", "kit.json", "game0/sdkconfig.defaults",
                         "audio/m1_audio.c", "audio/m1_audio.h", "audio/CMakeLists.txt"])
    for component in ("game_display", "game_keys", "launcher_lcd", "launcher_battery",
                      "launcher_boot", "launcher_eeprom"):
        require_files(path / "game_sdk", [component + ".c", component + ".h"])
    require_files(path / "game_sdk", ["launcher_config.h", "jd9853_ips.h", "jd9853_tn.h"])
    spec = json.loads((path / "kit.json").read_text(encoding="utf-8"))
    if (not isinstance(spec, dict) or spec.get("adapter") != "m1-v11"
            or spec.get("board") != "WLX-TMDCJ-M1 V1.1" or spec.get("target") != "esp32s3"
            or spec.get("idf") != "6.0.1" or spec.get("status") != "integration"
            or spec.get("app_limit_bytes") != 2400000
            or not all(isinstance(spec.get(k), dict) for k in ("profiles", "panels", "layouts"))
            or not isinstance(spec.get("current"), str) or spec["current"] not in spec["profiles"]):
        raise ValueError("不兼容的 M1 V1.1 套件清单，检查 kit.json 和工具版本")
    version = (path / "VERSION").read_text(encoding="ascii").strip()
    if not re.fullmatch(r"0\.2\.\d+", version):
        raise ValueError("此适配器需要 Game SDK 0.2.x")
    return spec


def profile(path, hardware=None):
    spec = manifest(path)
    if spec is None:
        if hardware is not None:
            raise ValueError("外接旧套件不支持 --hardware，请核对 --kit 和 M1_KIT")
        return None
    if hardware not in spec["profiles"]:
        raise ValueError("请核实主板、屏型和分区后指定 --hardware，支持 " + " / ".join(spec["profiles"]))
    try:
        item = spec["profiles"][hardware]
        panel = item["panel"]
        layout = item["layout"]
        lcd = spec["panels"][panel]
        table = spec["layouts"][layout]
        version = item["launcher_reference"]
        # Scope this adapter to reviewed JD9853 controllers and the two known layouts.
        if (panel not in ("jd9853-tn", "jd9853-ips")
                or not re.fullmatch(r"\d\.\d\.\d", version)
                or hardware != "m1-" + version.replace(".", "") + "-" + panel.split("-")[1]
                or layout not in ("legacy", "save-100k")
                or (item["basis"] == "legacy-10-entries") != (layout == "legacy")
                or table["partitions"] != ("partitions-1.1.csv" if layout == "legacy" else "partitions.csv")
                or not re.fullmatch("[0-9a-f]{64}", table["partition_sector_sha256"])
                or not re.fullmatch("[0-9a-f]{64}", lcd["lcd_init_sha256"])
                or not isinstance(lcd["lcd_init_steps"], int) or not 1 <= lcd["lcd_init_steps"] <= 128
                or not lcd["panel_model"] or not item["basis"]):
            raise ValueError("M1 硬件配置与屏型或分区不符")
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("M1 硬件清单字段不完整") from exc
    return dict(spec, hardware=hardware, panel=panel, layout=layout, basis=item["basis"],
                launcher_reference=version, panel_model=lcd["panel_model"],
                lcd_init_sha256=lcd["lcd_init_sha256"], lcd_init_steps=lcd["lcd_init_steps"],
                partitions=table["partitions"], partition_sector_sha256=table["partition_sector_sha256"])


def check_layout(path, layout):
    """Reject misplaced saves before building. After compilation check the full sector digest."""
    with path.open(encoding="utf-8-sig") as f:
        rows = [[v.strip() for v in r] for r in csv.reader(f)
                if r and r[0].strip() and not r[0].lstrip().startswith("#")]
    save = 0x19000 if layout == "save-100k" else 0
    if len(rows) != (14 if save else 10) or len({r[0] for r in rows}) != len(rows):
        raise ValueError("M1 分区数量或名称不匹配")
    expected = []
    for i in range(4):
        address = 0x420000 + i * 0x2F0000
        size = 0x2F0000 - save
        expected.append((f"game_{i}", "app", f"ota_{i}", address, size))
        if save:
            expected.append((f"save_{i}", "data", "0x40", address + size, save))
    actual = [(r[0], r[1], r[2], int(r[3], 0), int(r[4], 0)) for r in rows
              if len(r) >= 5 and r[0].startswith(("game_", "save_"))]
    if actual != expected:
        raise ValueError("M1 应用与存档布局不匹配")


def describe(spec):
    return {k: spec[k] for k in ("hardware", "board", "adapter", "launcher_reference", "basis",
                                 "panel", "panel_model", "lcd_init_steps", "lcd_init_sha256", "layout")}


def inspect(name, path, hardware=None):
    if name == "panel":
        require_files(path.parent, (path.name,))
        # The reference panel imports these files even in browser-only mode.
        script = path.read_text(encoding="utf-8")
        if not all(flag in script for flag in ("--app", "--browser-runtime", "--port", "--lcd-endian", "--app-name")):
            raise ValueError("面板缺少 M1 应用预览参数，请核对版本")
        if "from browser_app import BrowserApp" in script:
            require_files(path.parent, PANEL)
        return
    if name == "runtime":
        require_files(path, ASSETS)
        return
    sdk = path / "game_sdk"
    if not sdk.is_dir():
        raise FileNotFoundError("本版缺少 M1 构建套件 game_sdk/、game0/ 配置或分区表，请核对整套 SDK")
    require_files(sdk, ["game_display.c"])
    stage_display((sdk / "game_display.c").read_text(encoding="utf-8"))
    require_files(sdk, ["CMakeLists.txt"])
    check_headers(sdk, HEADERS)
    if not any(nonempty(path / "game0" / name) for name in ("sdkconfig.defaults", "sdkconfig")):
        raise FileNotFoundError("game0 缺少 sdkconfig.defaults 或 sdkconfig")
    spec = profile(path, hardware)
    table = spec["partitions"] if spec else "partitions.csv"
    require_files(path, [table])
    slot_limit(path / table)
    if spec:
        check_layout(path / table, spec["layout"])
    return spec


def check(name, override=None, hardware=None):
    result = {"source": "cli" if override else "env" if os.environ.get("M1_" + name.upper()) else "repo"}
    try:
        path = locate(name, override)
        result["path"] = str(path)
        spec = inspect(name, path, hardware)
        if spec:
            result.update(describe(spec),
                          game_sdk_version=(path / "VERSION").read_text(encoding="ascii").strip(),
                          stage=spec["status"], partition_sector_sha256=spec["partition_sector_sha256"])
        return dict(result, status="FOUND")
    except FileNotFoundError as exc:
        hint = ("请在新目录解压完整同版套件，保留原作品。预览工具单独提供，见 sdk/README.md。"
                if result["source"] == "repo" else "检查指定位置或清除覆盖后使用仓库内套件。")
        return dict(result, status="MISSING", detail=str(exc), next=hint)
    except PermissionError as exc:
        return dict(result, status="DENIED", detail=str(exc), next="核对该目录的读取权限")
    except (ValueError, OSError) as exc:
        return dict(result, status="INCOMPATIBLE", detail=str(exc), next="使用同版 M1 套件，不自动改写旧 SDK")
