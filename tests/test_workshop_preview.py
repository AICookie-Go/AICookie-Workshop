"""Offline acceptance of the standalone Workshop preview extension."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools.lite.package_preview import assemble


class WorkshopPreview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.app = self.root / "AICookie-Workshop"
        self.ideas = self.app / "ideas"
        self.ideas.mkdir(parents=True)
        self.kit = assemble(self.root)
        self.bundle = next(self.root.glob("AICookie-Preview-*.zip"))

    def call(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", *args],
                                cwd=self.app, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout if ok else result.stderr

    def prepare(self):
        self.call(self.bundle, self.app, "run", "tools/creator.py")
        return next(self.app.glob("preview-v*"))

    def test_reproducible_and_pinned(self):
        self.assertEqual(self.kit.read_bytes(), assemble(self.root / "rebuild").read_bytes())
        with zipfile.ZipFile(self.kit) as z:
            digest = hashlib.sha256(z.read(self.bundle.name)).hexdigest()
            for ext in ("sh", "ps1"):
                script = z.read("start." + ext).decode()
                self.assertIn(digest, script)
                self.assertIn(self.bundle.name, script)
            self.assertFalse(any(name.startswith(("ideas/", ".aicookie/", "builds/")) for name in z.namelist()))

    def test_existing_ideas_and_service_boundary(self):
        plain = self.ideas / "plain.c"
        plain.write_bytes(b'#include "play.h"\n// #include "play_services.h"\n')
        creator = self.prepare() / "tools/creator.py"
        info = json.loads(self.call(creator, "capabilities"))
        self.assertEqual(info["bundled_m1"]["services_bin"], "BLOCKED")
        for name in ("guide", "skill", "header", "example"):
            self.assertTrue((self.app / info[name]).is_file())
        self.call(creator, "new", "weather", "--from-example", "connected")
        self.assertTrue((self.ideas / "weather.test.json").is_file())
        self.call(creator, "new", "weather", "--from-example", "connected", ok=False)
        self.call(creator, "new", "plain", "--from-example", "connected", ok=False)
        self.assertFalse((self.ideas / "plain.test.json").exists())
        self.assertIn("play_services.h", self.call(self.bundle, self.app, "bin", "ideas/weather.c", ok=False))
        self.call(self.bundle, self.app, "bin", "ideas/plain.c")
        self.call(self.bundle, self.app, "bin", "../ideas/plain.c", ok=False)

    def test_preserve_edits(self):
        data = self.prepare() / "tools/creator.py"
        data.write_bytes(b"local edits")
        self.call(self.bundle, self.app, "run", "tools/creator.py", ok=False)
        self.assertEqual(data.read_bytes(), b"local edits")

    def test_upgrade_preserves_old_candidate_and_doctor_does_not_install(self):
        old = self.app / "preview-v0.5.0"
        old.mkdir()
        (old / "custom").write_bytes(b"keep")
        self.call(self.bundle, self.app, "doctor", ok=False)
        dest = self.app / "preview-v0.5.0-release"
        self.assertFalse(dest.exists())
        self.call(self.bundle, self.app, "setup")
        self.call(self.bundle, self.app, "doctor")
        self.assertTrue((dest / "workbuddy.py").is_file())
        self.assertEqual((old / "custom").read_bytes(), b"keep")
