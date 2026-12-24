"""Use the kit's host compiler only in workshop sessions."""
import os
from pathlib import Path


def host_command(cc):
    if os.environ.get("AICOOKIE_LITE") and Path(cc).name.lower() in ("zig", "zig.exe"):
        target = "x86_64-windows-gnu" if os.name == "nt" else "aarch64-macos"
        return [cc, "cc", "-target", target]
    return [cc]


def python_command():
    if os.getenv("AICOOKIE_LITE"):
        return r"& .\tools\workshop.ps1 run" if os.name == "nt" else "bash tools/workshop.sh run"
    return "python3"
