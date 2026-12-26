"""Verify the wire protocol of each compiled M1 panel against Launcher 1.2.1."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_creator import creator

BOARD = Path(__file__).resolve().parent / "m1_board"
SDK = creator.ROOT / "sdk/m1/game_sdk"
CC = creator.compiler()
# Reference init_steps with MADCTL 0x60. For each command, lowercase hex of
# command + payload; delays on their own 'wait N' line. LF, no trailing LF.
SEQUENCES = {
    "TN": (25, "efbbc81ccabbb491dcb3823d1fa991850c9b912d90d90d8e0bf990a064b86efb"),
    "IPS": (26, "7657265371a09ec661e2abfd0c0e9a57b2c0251eb48148eed8cccb63de258437"),
}


@unittest.skipUnless(CC, "A C11 compiler is required for LCD tests")
class PanelTests(unittest.TestCase):
    def compile_driver(self, *definitions):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        exe = Path(temp.name) / ("lcd.exe" if os.name == "nt" else "lcd")
        proc = subprocess.run([CC, "-std=c11", "-Wall", "-Wextra", "-Werror",
                               "-I", BOARD / "lcd_mock", "-I", BOARD / "mock", "-I", SDK,
                               *["-DAICOOKIE_LCD_JD9853_" + item for item in definitions],
                               BOARD / "test_lcd.c", SDK / "launcher_lcd.c", "-o", exe],
                              cwd=temp.name, capture_output=True, timeout=60)
        return exe, proc

    def test_requires_exactly_one_valid_panel(self):
        for defs in ((), ("TN=1", "IPS=1"), ("TN=0",), ("IPS=2",), ("OTHER=1",)):
            with self.subTest(defs=defs):
                _, proc = self.compile_driver(*defs)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn(b"JD9853", proc.stderr)

    def test_spi_and_backlight(self):
        for panel, (count, expected) in SEQUENCES.items():
            with self.subTest(panel=panel):
                exe, proc = self.compile_driver(panel + "=1")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                for fault in ("init", "frame", "on", ""):
                    run = subprocess.run([exe, fault], cwd=exe.parent, capture_output=True, timeout=10)
                    self.assertEqual(run.returncode, 0, (fault, run.stderr))
                self.assertIn(("JD9853 " + panel).encode(), run.stderr)
                lines = run.stdout.decode("ascii").splitlines()
                self.assertEqual(lines[:3], ["light 0", "01", "wait 150"])
                self.assertEqual(sha256("\n".join(lines[3:4+count]).encode()).hexdigest(), expected)
                self.assertEqual(lines[4+count:], [
                    "2a0000013f", "2b000000ef", "2c", "2a00000000", "2b00000000", "2c",
                    "29", "light 1", "wait 10",
                ])
