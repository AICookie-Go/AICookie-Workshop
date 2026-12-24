"""Exercise the actual M1 drivers against a virtual clock, pins and boot record."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_creator import creator

TESTS = Path(__file__).resolve().parent / "m1_board"
SDK = creator.ROOT / "sdk/m1/game_sdk"
CC = creator.compiler()


@unittest.skipUnless(CC, "A C11 compiler is required for the board mocks")
class M1BoardTests(unittest.TestCase):
    def build(self, test, driver):
        folder = tempfile.TemporaryDirectory(prefix="m1-board-")
        self.addCleanup(folder.cleanup)
        exe = Path(folder.name) / (test + (".exe" if os.name == "nt" else ""))
        subprocess.run([CC, "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-I", TESTS / "mock", "-I", SDK, TESTS / (test + ".c"),
                        SDK / (driver + ".c"), "-o", exe], cwd=folder.name,
                       check=True, timeout=60)
        return exe

    def test_boot_marker(self):
        exe = self.build("test_boot", "launcher_eeprom")
        subprocess.run([exe], cwd=exe.parent, check=True, timeout=10)

    def test_keys(self):
        exe = self.build("test_keys", "game_keys")
        # A new process resets all driver statics between scenarios.
        for case in ("gpio", "sweep", "short", "grace", "combo", "fault", "boot", "config"):
            with self.subTest(case=case):
                subprocess.run([exe, case], cwd=exe.parent, check=True, timeout=10)
