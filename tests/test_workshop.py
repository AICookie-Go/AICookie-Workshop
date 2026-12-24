"""Cross-check the native launchers, payload pins and workshop routing without binary assets."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.lite import workshop
from tools.host_cc import host_command
from tools import idf_env

ROOT = Path(__file__).resolve().parents[1]


class WorkshopTests(unittest.TestCase):
    def test_native_python_pins_and_platforms(self):
        data = json.loads((ROOT / "tools/lite/manifest.json").read_bytes())
        self.assertEqual(data["version"], (ROOT / "iterations/VERSION").read_text().strip())
        self.assertEqual(data["idf"], idf_env.VERSION)
        self.assertEqual(data["target"], "esp32s3")
        self.assertEqual(set(data["platforms"]), {"macos-arm64", "windows-x64"})
        for platform, assets in data["platforms"].items():
            wrapper = "workshop.ps1" if platform == "windows-x64" else "workshop.sh"
            launcher = (ROOT / "tools" / wrapper).read_text(encoding="utf-8")
            self.assertIn(assets["python"]["file"], launcher)
            self.assertIn(assets["python"]["sha256"], launcher)
            self.assertEqual(set(assets), {"python", "wheels", "xtensa", "idf", "zig"})
            for item in assets.values():
                self.assertRegex(item["file"], r"^[a-z0-9][a-z0-9.\-]+$")
                self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
                self.assertGreater(item["bytes"], 0)
            source = json.loads((ROOT / f"tools/lite/xtensa-{platform}.json").read_bytes())
            self.assertEqual(source["sha256"], assets["xtensa"]["sha256"])

    @unittest.skipUnless(hasattr(hashlib, "file_digest"), "Workshop ships Python 3.11")
    def test_corrupt_and_missing_files_stop_setup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.tar.xz"
            item = {"bytes": 2, "sha256": hashlib.sha256(b"ok").hexdigest()}
            with self.assertRaisesRegex(ValueError, "缺少"):
                workshop.check(path, item)
            path.write_bytes(b"no")
            with self.assertRaisesRegex(ValueError, "校验失败"):
                workshop.check(path, item)
            path.write_bytes(b"ok")
            workshop.check(path, item)

    def test_no_fallback_to_other_idf(self):
        with patch.dict("os.environ", {"AICOOKIE_LITE": "1", "CC": "zig"}), \
                patch.object(idf_env, "_verify", side_effect=ValueError("bad kit")) as verify, \
                patch.object(idf_env, "_installations") as fallback:
            with self.assertRaisesRegex(ValueError, "bad kit"):
                idf_env.resolve_idf()
            self.assertNotIn("CC", verify.call_args.args[1])
            fallback.assert_not_called()
            self.assertEqual(host_command("zig")[:2], ["zig", "cc"])
            self.assertEqual(host_command("clang"), ["clang"])
