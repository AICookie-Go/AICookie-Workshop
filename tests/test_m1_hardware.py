"""Keep independently verified panel and partition combinations reproducible."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/m1_play"))
import flow
import kit

SDK = ROOT / "sdk/m1"
SOURCE = ROOT / "examples/original/stopwatch.c"
PROFILES = {
    "m1-121-ips": ("1.2.1", "ips", "save-100k"),
    "m1-120-tn": ("1.2.0", "tn", "save-100k"),
    "m1-120-ips": ("1.2.0", "ips", "save-100k"),
    "m1-110-tn": ("1.1.0", "tn", "legacy"),
}


class HardwareTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_all_registered_builds(self):
        spec = kit.manifest(SDK)
        self.assertEqual(spec["current"], "m1-121-ips")
        self.assertEqual(set(spec["profiles"]), set(PROFILES))
        for key, (reference, panel, layout) in PROFILES.items():
            with self.subTest(key=key):
                out = self.root / key
                meta = kit.inspect("kit", SDK, key)
                flow.generate(SDK, out, play_source=SOURCE, hardware=key)
                data = json.loads((out / "level.json").read_bytes())
                self.assertEqual(data["hardware"], key)
                self.assertEqual(data["launcher_reference"], reference)
                self.assertEqual(data["layout"], layout)
                self.assertEqual(data["panel"], "jd9853-" + panel)
                self.assertEqual(data["expected_partition_sha256"], meta["partition_sector_sha256"])
                self.assertEqual(data["source_sha256"], flow.digest(SOURCE))
                self.assertTrue(flow.app_label(data).endswith(key))
                cmake = (out / "game_sdk/CMakeLists.txt").read_text(encoding="utf-8")
                self.assertEqual(cmake.count("AICOOKIE_LCD_"), 1)
                self.assertIn("AICOOKIE_LCD_JD9853_" + panel.upper() + "=1", cmake)
                kit.check_layout(out / "partitions.csv", layout)
                self.assertEqual(kit.slot_limit(out / "partitions.csv"),
                                 0x2D7000 if layout == "save-100k" else 0x2F0000)

    def test_never_guess_from_firmware_or_fall_back(self):
        for key in (None, "", "1.2.0", "m1-121-tn", "m1-100-tn", "../bad"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "--hardware"):
                flow.generate(SDK, self.root / "out", play_source=SOURCE, hardware=key)
        self.assertFalse((self.root / "out").exists())
        with self.assertRaisesRegex(ValueError, "外接"):
            kit.profile(self.root, "m1-121-ips")

    def test_mislabelled_panel_or_layout(self):
        copy = self.root / "kit"
        shutil.copytree(SDK, copy)
        path = copy / "kit.json"
        for field, value in (("panel", "jd9853-tn"), ("layout", "legacy"),
                             ("launcher_reference", "1.2.0")):
            spec = kit.manifest(SDK)
            spec["profiles"]["m1-121-ips"][field] = value
            path.write_text(json.dumps(spec))
            self.assertEqual(kit.check("kit", copy, "m1-121-ips")["status"], "INCOMPATIBLE")

    def test_missing_shifted_or_overlapping_saves(self):
        table = self.root / "partitions.csv"
        source = (SDK / "partitions.csv").read_text(encoding="utf-8")
        for old, new in (("save_2", "save_1"), ("0x6f7000", "0x6f8000"), ("0x40,", "0x41,"),
                         ("0x19000", "0x18000"), ("0x2d7000", "0x2f0000")):
            table.write_text(source.replace(old, new, 1), encoding="utf-8")
            with self.assertRaises(ValueError):
                kit.check_layout(table, "save-100k")
        with self.assertRaises(ValueError):
            kit.check_layout(SDK / "partitions-1.1.csv", "save-100k")

    def test_full_lcd_table_including_delay_is_required(self):
        payload = bytes.fromhex("df9853") + bytes(33)
        lcd = dict(lcd_init_steps=1, lcd_init_sha256=hashlib.sha256(payload).hexdigest())
        self.assertTrue(flow.contains_lcd(b"prefix" + payload + b"suffix", lcd))
        self.assertFalse(flow.contains_lcd(payload[:-1], lcd))
        self.assertFalse(flow.contains_lcd(payload[:-1] + b"X", lcd))
