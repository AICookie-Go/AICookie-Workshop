"""Check the entry links and CLI targets that creators and agents actually follow."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINEERING = ROOT / "docs/development/engineering"


def read(path):
    return path.read_text(encoding="utf-8")


def commands(page):
    return re.findall(r"^python3 tools/m1_play/flow\.py (.+)$", read(ENGINEERING / page), re.M)


class CreatorRoutes(unittest.TestCase):
    def test_only_firmware_row_links_to_setup_and_build(self):
        menu = read(ROOT / "README.md").split("## 我从哪里开始\n", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in menu.splitlines() if line.startswith("|")]
        firmware = [row for row in rows if "environment-setup.md" in row or "build-and-test.md" in row]
        self.assertEqual(len(firmware), 1)
        self.assertIn("环境准备](docs/development/engineering/environment-setup.md)", firmware[0])
        self.assertIn("构建与测试](docs/development/engineering/build-and-test.md)", firmware[0])
        self.assertTrue(any("host-setup.md" in row and row != firmware[0] for row in rows))
        self.assertTrue(any("simulator-testing.md#预览已有-bin" in row and row != firmware[0] for row in rows))

    def test_host_setup_never_requests_firmware_tools(self):
        for name in ("tools/setup-host.sh", "tools/setup-host.ps1", "tools/creator.py",
                     "create/index.md", "docs/offline.md"):
            with self.subTest(path=name):
                text = read(ROOT / name)
                self.assertIn("host-setup.md", text)
                self.assertNotIn("engineering/environment-setup.md", text)
        for forbidden in ("flow.py", "idf.py", "eim install", "build-and-test.md"):
            self.assertNotIn(forbidden, read(ENGINEERING / "host-setup.md"))

    def test_stages_use_only_their_own_targets(self):
        self.assertEqual(commands("environment-setup.md"), ["doctor --target build --hardware m1-121-ips"])
        build = commands("build-and-test.md")
        self.assertEqual(len(build), 2)
        self.assertTrue(build[0].startswith("build --source "))
        self.assertNotIn("--preview", build[0])
        self.assertIn("--preview", build[1])
        preview = commands("simulator-testing.md")
        self.assertEqual(preview[0], "doctor --target preview")
        self.assertTrue(preview[1].startswith("preview --bin "))
        self.assertEqual(len(preview), 2)
