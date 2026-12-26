"""Exercise the Workshop upgrade path without network, a device or an ESP-IDF installation."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools.lite.package_m1 import FILES, offline, package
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
            spec = json.loads(archive.read("sdk/m1/kit.json"))
            for panel in spec["panels"]:
                self.assertIn("sdk/m1/game_sdk/" + panel.replace("-", "_") + ".h", manifest["files"])
            for layout in spec["layouts"].values():
                self.assertIn("sdk/m1/" + layout["partitions"], manifest["files"])
            guide = (ROOT / "M1-BUILD.md").read_text(encoding="utf-8")
            self.assertEqual(set(re.findall(r"m1-\d+-(?:tn|ips)", guide)), set(spec["profiles"]))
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
                self.assertIn("--hardware", entry)
                self.assertEqual(set(re.findall(r"m1-\d+-(?:tn|ips)", entry)), set(spec["profiles"]))
                self.assertNotIn("m1-v0.4.0", entry)
                self.assertIn("releases/download/", entry)
        # The release ZIP and the two launcher pins must agree byte for byte.
        mac = re.search(r'verify "\$zip" ([0-9a-f]{64})', (ROOT / "start.sh").read_text()).group(1)
        self.assertEqual(mac, hashlib.sha256(module.read_bytes()).hexdigest())
        self.assertIn(mac, (ROOT / "start.ps1").read_text())

    @unittest.skipUnless(shutil.which("bash"), "bash required")
    def test_hardware_is_required_before_opening_an_activity(self):
        script = self.stage / "start-060.sh"
        shutil.copyfile(ROOT / "start.sh", script)
        for flags in ([], ["--hardware", ""], ["--hardware", "m1-121-tn"],
                      ["--hw", "m1-121-ips"], ["--hardware", "m1-120-ips", "extra"]):
            with self.subTest(flags=flags):
                result = subprocess.run(["bash", script, "bin", "ideas/play.c", *flags],
                                        capture_output=True, cwd=self.stage, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertRegex(result.stderr.decode(), "--hardware|未知硬件")
                self.assertEqual(list(self.stage.iterdir()), [script])

    @unittest.skipUnless(shutil.which("ditto"), "macOS native extraction required")
    def test_pinned_download_reuse_and_argument_forwarding(self):
        # Use the actual installer and real module, stubbing network, environment setup and IDF.
        module = package(self.stage / "assets")
        app = self.stage / "AICookie-Workshop"
        for name in ("ideas/play.c", "m1-v0.4.0/old", "tools/workshop.sh", "09967576cc91/probe.sha256"):
            path = app / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"keep")
        (app / "tools/workshop.sh").write_text('printf "%s\\n" "$@" > received', encoding="ascii")
        entry = (ROOT / "start.sh").read_text(encoding="utf8")
        script = self.stage / "start.sh"
        script.write_text(entry[:entry.index('[ "$(uname')] +
                          entry[entry.index("verify() {"):entry.index("check_source() {")] +
                          entry[entry.index("fetch() {"):entry.index('if [ ! -e "$app" ]; then')].replace(
                              "/usr/bin/curl", "fake_curl") + """
home="$app"
fake_curl() {
    while [ "$1" != -o ]; do shift; done
    echo "$3" >> requests
    cp "$root/assets/$archive" "$2"
}
""" + entry[entry.index("check_module() {"):], encoding="utf8")
        for target in ("m1-121-ips", "m1-120-tn"):
            args = ["ideas/play.c", "--hardware", target]
            subprocess.run(["bash", script, "bin", *args], check=True, cwd=self.stage, timeout=8)
            received = (self.stage / "received").read_text().splitlines()
            self.assertEqual(received, ["run", "m1-v0.6.0/tools/workshop_bin.py", *args])
        expected = "https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.6.0/" + module.name
        self.assertEqual((self.stage / "requests").read_text().splitlines(), [expected])
        self.assertEqual((app / "m1-v0.4.0/old").read_bytes(), b"keep")
        self.assertEqual((app / "ideas/play.c").read_bytes(), b"keep")

    def test_sdk_changes_require_a_fresh_module_version(self):
        repo = self.stage / "repo"
        shutil.copytree(ROOT / "sdk/m1", repo / "sdk/m1")
        for name in FILES:
            rel = "iterations/M1_VERSION" if name == "iterations/VERSION" else name
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, repo / rel)
        version = repo / "iterations/M1_VERSION"
        version.write_bytes(b"0.6.0\n")
        out = self.stage / "dist"
        lock_path = repo / "sdk/m1.lock.json"
        shutil.copyfile(ROOT / "sdk/m1.lock.json", lock_path)
        lock = json.loads(lock_path.read_bytes())
        with patch("tools.lite.package_m1.ROOT", repo):
            driver = repo / "sdk/m1/audio/m1_audio.c"
            driver.write_bytes(driver.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "m1_audio.c"):
                package(out)
            lock["sha256"]["audio/m1_audio.c"] = hashlib.sha256(driver.read_bytes()).hexdigest()
            lock_path.write_text(json.dumps(lock))
            with self.assertRaisesRegex(ValueError, "M1_VERSION"):
                package(out)
            self.assertFalse(out.exists())
            version.write_bytes(b"0.6.1\n")
            with zipfile.ZipFile(package(out)) as z:
                meta = json.loads(z.read("module.json"))
                self.assertEqual(meta["sdk"], {k: lock[k] for k in ("repository", "tag", "commit", "game_sdk")})
                self.assertEqual({k: v for k, v in meta["files"].items() if k.startswith("sdk/m1/")},
                                 {"sdk/m1/" + k: v for k, v in lock["sha256"].items()})

    def test_offline_bundle_is_self_consistent(self):
        module = package(self.stage)
        with zipfile.ZipFile(offline(module)) as archive:
            self.assertEqual(set(archive.namelist()), {module.name, "start-060.sh", "start-060.ps1",
                                                        "M1-BUILD.md", "M1-SHA256.txt"})
            for line in archive.read("M1-SHA256.txt").decode().splitlines():
                sha, name = line.split("  ")
                self.assertEqual(sha, hashlib.sha256(archive.read(name)).hexdigest())
            self.assertEqual(archive.read(module.name), module.read_bytes())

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
