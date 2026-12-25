"""Check published script pins and refusal cases without network or an SDK."""
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MAC_ARCHIVE = "AICookie-Workshop-v0.2.0-macos-arm64.zip"


class FolderEntryTests(unittest.TestCase):
    def test_script_links_and_pins(self):
        guide = (ROOT / "START.md").read_text(encoding="utf8")
        version = (ROOT / "iterations/VERSION").read_text().strip()
        for name in ("start.sh", "start.ps1"):
            content = (ROOT / name).read_bytes()
            self.assertIn(hashlib.sha256(content).hexdigest(), guide)
            self.assertIn(f"/AICookie-Go/AICookie-Workshop/v{version}/{name}", guide)
            self.assertIn(b"AICOOKIE_WORKSHOP_HOME", content)
            self.assertIn(b".aicookie", content)
            self.assertIn(b"v0.2.0", content)
            self.assertNotIn(b"gh release", content)

    @unittest.skipUnless(platform.system() == "Darwin" and platform.machine() == "arm64", "Apple Silicon")
    def test_bad_zip_and_unmanaged_project_are_preserved(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as d:
            work = Path(d)
            shutil.copyfile(ROOT / "start.sh", work / "start.sh")
            for command in ("doctor", "run tools/creator.py list"):
                r = subprocess.run(["bash", "start.sh", *command.split()], cwd=d, capture_output=True, timeout=5)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(len(list(work.iterdir())), 1)
            zipfile = work / MAC_ARCHIVE
            zipfile.write_bytes(b"corrupt")
            r = subprocess.run(["bash", "start.sh", "setup"], cwd=d, capture_output=True, timeout=5)
            self.assertIn(b"SHA-256", r.stderr)
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(zipfile.read_bytes(), b"corrupt")
            project = work / "AICookie-Workshop"
            self.assertFalse(project.exists())
            project.mkdir()
            author = project / "original.c"
            author.write_bytes(b"keep")
            r = subprocess.run(["bash", "start.sh", "setup"], cwd=d, capture_output=True, timeout=5)
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(author.read_bytes(), b"keep")
            self.assertFalse((work / ".aicookie").exists())

    @unittest.skipUnless(platform.system() == "Darwin" and platform.machine() == "arm64", "Apple Silicon")
    def test_preview_download_and_corrupt_cache(self):
        from tools.lite.package_preview import assemble
        with tempfile.TemporaryDirectory(dir="/tmp") as d:
            work = Path(d)
            assets = work / "assets"
            assemble(assets)
            bundle = next(assets.glob("AICookie-Preview-*.zip"))
            entry = (ROOT / "start.sh").read_text()
            # Replace only the network and base kit for this isolated download test.
            fetch = entry[entry.index("fetch() {"):entry.index('if [ ! -e "$app" ]; then')]
            install = entry[entry.index("preview_sha="):entry.index('if [ "$action" = setup ]; then\n    /bin/bash')]
            script = (entry[:entry.index('if [ "$#" -gt')] +
                      entry[entry.index("verify() {"):entry.index("check_source() {")] +
                      fetch.replace("/usr/bin/curl", "fake_curl") + """
fake_curl() {
    while [ "$1" != -o ]; do shift; done
    echo "$3" >> requests
    cp "$root/assets/$archive" "$2"
}
""" + install)
            (work / "start.sh").write_text(script)

            def run(action, passed):
                result = subprocess.run(["bash", "start.sh", action], cwd=work, capture_output=True, timeout=8)
                self.assertEqual(result.returncode == 0, passed, result.stderr)

            run("doctor", False)
            self.assertFalse((work / "requests").exists())
            good = bundle.read_bytes()
            bundle.write_bytes(b"truncated")
            run("setup", False)
            cached = work / bundle.name
            self.assertFalse(cached.exists())
            bundle.write_bytes(good)
            run("setup", True)
            run("setup", True)
            run("doctor", True)
            self.assertEqual(cached.read_bytes(), good)
            cached.write_bytes(b"corrupt")
            run("setup", False)
            self.assertEqual(cached.read_bytes(), b"corrupt")
            url = "https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.5.0/" + bundle.name
            self.assertEqual((work / "requests").read_text().splitlines(), [url, url])

    def test_fetch_failure_message_under_bash32(self):
        # macOS /bin/bash is 3.2, where "$status）" with set -u raises unbound variable.
        entry = (ROOT / "start.sh").read_text(encoding="utf-8")
        fetch = entry[entry.index("fetch() {"):entry.index('if [ ! -e "$app" ]; then')]
        script = (
            "set -euo pipefail\n"
            "fail() { printf '%s\\n' \"$*\" >&2; exit 2; }\n"
            "repo=AICookie-Go/AICookie-Workshop\n"
            "release=v0.4.0\n"
            "archive=AICookie-M1-v0.4.0.zip\n"
            "stage=/tmp\n"
            + fetch.replace("/usr/bin/curl", "fake_curl")
            + "fake_curl() { printf '000'; return 35; }\n"
            + "fetch\n"
        )
        r = subprocess.run(["/bin/bash", "-c", script], capture_output=True, text=True, timeout=5)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertNotIn("unbound variable", r.stderr)
        self.assertIn("HTTP 000", r.stderr)
        self.assertIn("AICookie-M1-v0.4.0.zip", r.stderr)

    def test_shell_scripts_brace_vars_before_non_ascii(self):
        r = subprocess.run(
            ["python3", str(ROOT / "tools/check_repo.py"), "shell"],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
