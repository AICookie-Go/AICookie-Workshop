"""Bundled Game SDK registration, boundaries, and the actual LCD packing code."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/m1_play"))
import flow
import kit
from module_versions import versions

SOURCE = ROOT / "examples/original/stopwatch.c"
SDK = ROOT / "sdk/m1"


class GameSdkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="M1 integration ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "app"
        self.env = patch.dict(os.environ, M1_KIT="")
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_versions_and_docs_in_source_kit(self):
        result = kit.check("kit", hardware="m1-121-ips")
        self.assertEqual(result["status"], "FOUND", result)
        self.assertEqual(result["source"], "repo")
        self.assertEqual(result["game_sdk_version"], versions()["game_sdk_version"])
        self.assertEqual(kit.profile(SDK, "m1-121-ips")["idf"], flow.VERSION)
        modules = (ROOT / "iterations/MODULES.md").read_text(encoding="utf-8")
        for prefix, field, folder in [
             ("game-sdk", "game_sdk_version", SDK),
             ("m1-play", "m1_play_version", ROOT / "tools/m1_play"),
             ("play-runtime", "play_runtime_version", ROOT / "main/play_runtime")]:
            self.assertTrue((folder / "README.md").is_file())
            self.assertIn(prefix + "-v" + versions()[field], modules)
        for folder in ["audio", "game0", "game_sdk"]:
            self.assertTrue((SDK / folder / "README.md").is_file())

    def test_missing_incompatible_and_wrong_board(self):
        copy = self.root / "copy"
        shutil.copytree(SDK, copy)
        p = copy / "kit.json"
        spec = json.loads(p.read_text())
        spec["board"] = "V1.0"
        p.write_text(json.dumps(spec))
        self.assertEqual(kit.check("kit", copy, hardware="m1-121-ips")["status"], "INCOMPATIBLE")
        p.unlink()
        self.assertEqual(kit.check("kit", copy, hardware="m1-121-ips")["status"], "MISSING")
        shutil.copyfile(SDK / p.name, p)
        table = copy / "partitions.csv"
        table.write_text(table.read_text(encoding="utf-8").replace("0x420000", "0x410000"), encoding="utf-8")
        self.assertEqual(kit.check("kit", copy, hardware="m1-121-ips")["status"], "INCOMPATIBLE")
        (copy / "audio/m1_audio.c").unlink()
        self.assertEqual(kit.check("kit", copy, hardware="m1-121-ips")["status"], "MISSING")

    def test_versioned_project_uses_same_source_and_local_components(self):
        flow.generate(SDK, self.out, play_source=SOURCE, hardware="m1-121-ips")
        main = self.out / "game0/main"
        data = json.loads((self.out / "level.json").read_text())
        self.assertEqual(data["source_sha256"], flow.digest(SOURCE))
        self.assertEqual((main / "play.c").read_bytes(), SOURCE.read_bytes())
        self.assertEqual(data["app_limit_bytes"], 2400000)
        for key, val in versions().items():
            self.assertEqual(data[key], val)
        self.assertNotIn("gpio_get_level", (main / "game0_main.c").read_text(encoding="utf-8"))
        self.assertFalse((main / "idf_component.yml").exists())
        self.assertTrue((self.out / "game0/components/m1_audio/m1_audio.c").is_file())
        self.assertFalse((self.out / "game0/managed_components").exists())
        with patch.object(flow.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "联调版"):
                flow.confirm(self.out, "0"*64, Path("unused"))
            run.assert_not_called()
        with self.assertRaisesRegex(ValueError, "双轨"):
            flow.generate(SDK, self.root / "legacy", "DEMO", "01"*8, hardware="m1-121-ips")

    def test_display_bytes_with_stub_lcd(self):
        flow.generate(SDK, self.out, play_source=SOURCE, hardware="m1-121-ips")
        sdk = self.out / "game_sdk"
        (self.root / "esp_heap_caps.h").write_text(
            "#include <stdlib.h>\n#define heap_caps_malloc(n,caps) malloc(n)\n"
            "#define heap_caps_calloc(n,size,caps) calloc(n,size)\n")
        cc = os.getenv("CC") or shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
        binary = self.root / ("test.exe" if os.name == "nt" else "test")
        subprocess.run([cc, "-std=c11", "-Wall", "-Werror", "-I", str(self.root), "-I", str(sdk),
                        str(ROOT / "tests/test_m1_display.c"), str(sdk / "game_display.c"),
                        "-o", str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
