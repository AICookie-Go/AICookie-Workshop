"""Version files travel with both a checkout and its source ZIP."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def version_at(folder):
    value = (folder / "VERSION").read_text(encoding="ascii").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", value):
        raise ValueError(f"无效版本号 {folder.name}/VERSION")
    return value


def versions(kit=None):
    return {
        "toolkit_version": version_at(ROOT / "iterations"),
        "game_sdk_version": version_at(kit if kit is not None else ROOT / "sdk/m1"),
        "m1_play_version": version_at(ROOT / "tools/m1_play"),
        "play_runtime_version": version_at(ROOT / "main/play_runtime"),
    }
