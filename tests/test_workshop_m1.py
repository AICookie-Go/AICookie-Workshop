"""Exercise the Workshop upgrade path without network, a device or an ESP-IDF installation."""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

from tools.lite.package_m1 import package
from tools.workshop_bin import select_source, verify_module

ROOT = Path(__file__).resolve().parents[1]


class WorkshopM1Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stage = Path(temp.name).resolve()

    def test_release_pins_and_file_list(self):
        module = package(self.stage)
        revision = (ROOT / "iterations/M1_VERSION").read_text().strip()
        self.assertEqual(module.name, f"AICookie-M1-v{revision}.zip")
        with zipfile.ZipFile(module) as archive:
            manifest = json.loads(archive.read("module.json"))
            self.assertEqual(manifest["version"], revision)
            self.assertEqual(set(archive.namelist()), set(manifest["files"]) | {"module.json"})
            self.assertIn("sdk/m1/game_sdk/game_display.c", manifest["files"])
            self.assertFalse(any(n.startswith(("ideas/", "sdk/lite/")) or n.endswith((".bin", ".elf", ".sh"))
                                 for n in archive.namelist()))
            self.assertEqual(archive.read("tools/m1_play/open/play.h"),
                             (ROOT / "tools/m1_play/open/play.h").read_bytes())
            for script in ("start.sh", "start.ps1"):
                entry = (ROOT / script).read_text(encoding="utf8")
                for item in ("module.json", "tools/workshop_bin.py"):
                    self.assertIn(hashlib.sha256(archive.read(item)).hexdigest(), entry)
                self.assertIn(f"v{revision}", entry)
                self.assertIn("tools/workshop_bin.py", entry)
                self.assertIn("bin ideas/", entry)
        # Compression output can vary with zlib. Compare the pinned release hash
        # across launchers and check the actual ZIP when preparing a release.
        mac = re.search(r'verify "\$zip" ([0-9a-f]{64})', (ROOT / "start.sh").read_text()).group(1)
        self.assertIn(mac, (ROOT / "start.ps1").read_text())

    def test_reuse_rejects_changed_missing_and_unlisted_files(self):
        folder = self.stage / "module"
        with zipfile.ZipFile(package(self.stage)) as archive:
            archive.extractall(folder)
        verify_module(folder)
        driver = folder / "sdk/m1/audio/m1_audio.c"
        original = driver.read_bytes()
        driver.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            verify_module(folder)
        driver.unlink()
        with self.assertRaises(ValueError):
            verify_module(folder)
        driver.write_bytes(original)
        (folder / "tools/m1_play/extra.py").touch()
        with self.assertRaises(ValueError):
            verify_module(folder)

    def test_accept_only_local_play_sources(self):
        for directory in ("ideas", "examples/original"):
            path = self.stage / directory / "test-game.c"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"test")
            self.assertEqual(select_source(self.stage, f"{directory}/test-game.c"), path)
        for name in ("ideas/missing.c", "ideas/../examples/original/test-game.c",
                     "test-game.c", str(path), "ideas/test-game.c.py", "ideas/a/b.c"):
            with self.assertRaises(ValueError, msg=name):
                select_source(self.stage, name)
        link = self.stage / "ideas/link.c"
        try:
            link.symlink_to(path)
        except OSError:
            return
        with self.assertRaises(ValueError):
            select_source(self.stage, "ideas/link.c")
