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
