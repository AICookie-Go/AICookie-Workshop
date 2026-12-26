"""Contracts only. Synthetic images, a stub IDF and a test HTTP server, no real firmware."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_review import image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/m1_play"))
import flow
import kit

DISPLAY = ("memcpy(staging, cursor, chunk);\nvoid game_display_flush_rect("
           "memcpy(staging + i * row_bytes, src, row_bytes);")

FAKE_PANEL = '''# --app --app-name --browser-runtime --port --lcd-endian
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import sys
data = Path(sys.argv[sys.argv.index("--app")+1]).read_bytes()
class Response(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/device/app" else 400)
        self.end_headers()
        self.wfile.write(data)
with HTTPServer(("127.0.0.1", int(sys.argv[sys.argv.index("--port")+1])), Response) as http:
    print("http://127.0.0.1:%d/" % http.server_port, flush=True)
    http.handle_request()
'''


def put(path, contents=b"test"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)
    return path


class Targets(unittest.TestCase):
    def test_display_adaptation_preserves_each_rows_source_and_offset(self):
        full, partial = kit.stage_display(DISPLAY).split("void game_display_flush_rect(")
        self.assertIn("play_pack_rgb565_be(staging, (const uint16_t *)cursor, chunk / 2);", full)
        self.assertIn("play_pack_rgb565_be(staging + i * row_bytes, src, w);", partial)
        self.assertNotIn("cursor", partial)

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="M1 tests ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.sdk = self.root / "sdk"
        self.kit = self.sdk / "m1"
        self.out = self.root / "out"
        self.source = put(self.root / "sample.c", b"/* fixture */")
        for change in (patch.object(kit, "SDK", self.sdk),
                       patch.dict(os.environ, {"M1_KIT": "", "M1_PANEL": "", "M1_RUNTIME": "",
                                               "M1_OUTPUT": str(self.out)})):
            change.start()
            self.addCleanup(change.stop)

    def install_kit(self):
        for name in (*kit.HEADERS, "CMakeLists.txt"):
            put(self.kit / "game_sdk" / name)
        put(self.kit / "game_sdk/game_display.c", DISPLAY.encode())
        put(self.kit / "game0/sdkconfig.defaults")
        table = "".join(f"game_{i},app,ota_{i},,3M,\n" for i in range(4))
        put(self.kit / "partitions.csv", table.encode())

    def run_cli(self, *args, code=0):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            try:
                flow.main(list(map(str, args)))
            except SystemExit as exc:
                self.assertEqual(exc.code, code)
            else:
                self.assertEqual(code, 0)
        return buffer.getvalue()

    def test_missing_kit_does_not_create_project(self):
        with patch.object(flow, "resolve_idf", side_effect=ValueError("missing")), \
                patch.object(flow, "build") as build:
            data = json.loads(self.run_cli("build", "--source", self.source, code=2))
            self.assertEqual(set(data["checks"]), {"idf", "kit"})
            self.assertEqual(data["checks"]["kit"]["status"], "MISSING")
            self.assertEqual(data["checks"]["idf"]["status"], "UNAVAILABLE")
            build.assert_not_called()
            self.assertFalse(self.out.exists())

    def test_broken_override_and_incompatible_kit(self):
        self.install_kit()
        os.environ["M1_KIT"] = "relative"
        self.assertEqual(kit.check("kit")["status"], "INCOMPATIBLE")
        self.assertEqual(kit.check("kit", self.kit)["status"], "FOUND")
        os.environ["M1_KIT"] = str(self.kit)
        put(self.kit / "game_sdk/game_display.c", b"void game_display_flush(void) {}")
        result = kit.check("kit")
        self.assertEqual(result["source"], "env")
        self.assertIn("game_display_flush_rect", result["detail"])
        self.assertEqual(result["status"], "INCOMPATIBLE")
        self.install_kit()
        put(self.kit / "game0/sdkconfig.defaults", b"")
        self.assertEqual(kit.check("kit")["status"], "MISSING")
        self.install_kit()
        put(self.kit / "partitions.csv", b"factory,app,factory,,8M,\n")
        self.assertEqual(kit.check("kit")["status"], "INCOMPATIBLE")

    def test_leftover_external_kit_cannot_silently_select_old_pins(self):
        self.install_kit()
        os.environ["M1_KIT"] = str(self.kit)
        with patch.object(flow, "resolve_idf", return_value=([], {"IDF_PATH": "stub"})):
            data = json.loads(self.run_cli("build", "--source", self.source, code=2))
        self.assertEqual(data["checks"]["kit"]["status"], "INCOMPATIBLE")
        self.assertIn("M1_KIT", data["checks"]["kit"]["detail"])
        self.assertFalse(self.out.exists())

    def test_build_without_panel_and_preserve_artifact_when_preview_missing(self):
        self.install_kit()
        stub_env = {"IDF_PATH": "test-only"}
        payload = image(b"authored_play")

        def stub(cmd, cwd, env, stdout, **kwargs):
            self.assertIs(env, stub_env)
            self.assertEqual(cmd, ["python", "idf.py", "-D", "IDF_TARGET=esp32s3", "build"])
            put(cwd / "build/authored_play.bin", payload)
            stdout.write(b"To flash: untrusted factory instruction")
            return flow.subprocess.CompletedProcess(cmd, 0)

        with patch.object(flow, "resolve_idf", return_value=(["python", "idf.py"], stub_env)), \
                patch.object(flow.subprocess, "run", side_effect=stub) as run, \
                patch.object(flow.subprocess, "Popen") as panel:
            for combo in (False, True):
                out = self.root / ("combined" if combo else "build")
                args = ["build", "--source", self.source, "--out", out]
                output = self.run_cli(*args, *(["--preview"] if combo else []), code=2 if combo else 0)
                report = json.loads((out / "build-report.json").read_text())
                self.assertNotIn("To flash", output)
                self.assertEqual(report["source_sha256"], flow.digest(self.source))
                self.assertEqual(report["sha256"], hashlib.sha256(payload).hexdigest())
                self.assertEqual(Path(report["file"]).read_bytes(), payload)
                self.assertEqual((self.kit / "game_sdk/game_display.c").read_text(), DISPLAY)
                self.assertFalse((out / "preview.sha256").exists())
                if combo:
                    self.assertIn('"build": "PASS"', output)
                    self.assertIn('"preflight_ok": false', output)
            self.assertEqual(run.call_count, 2)
            panel.assert_not_called()

    def test_reject_practice_or_damaged_image_before_launch(self):
        with patch.object(flow.subprocess, "Popen") as start:
            for data in (image(), b"broken", image(b"authored_play")[:-1]):
                with self.assertRaises(ValueError):
                    self.run_cli("preview", "--bin", put(self.root / "bad.bin", data))
            start.assert_not_called()

    def install_preview(self):
        put(kit.locate("panel"), FAKE_PANEL.encode())
        for name in kit.ASSETS:
            put(kit.locate("runtime") / name)

    def test_preview_needs_no_idf(self):
        with patch.object(flow, "resolve_idf") as resolve:
            data = json.loads(self.run_cli("doctor", "--target", "preview", code=2))
            self.assertEqual(set(data["checks"]), {"panel", "runtime"})
            self.assertIn("esp_emu_bg.wasm", data["checks"]["runtime"]["detail"])
            put(kit.locate("panel"), FAKE_PANEL.encode() + b"\nfrom browser_app import BrowserApp\n")
            self.assertIn("browser_app.py", kit.check("panel")["detail"])
            self.install_preview()
            data = json.loads(self.run_cli("doctor", "--target", "preview"))
            self.assertTrue(data["preflight_ok"])
            self.assertFalse(self.out.exists())
            resolve.assert_not_called()

    def test_standalone_preview_receipt_and_busy_port(self):
        self.install_preview()
        app = put(self.root / "app.bin", image(b"authored_play"))
        children = []
        start = flow.subprocess.Popen

        def launch(*args, **kwargs):
            children.append(start(*args, **kwargs))
            return children[-1]

        with socket.socket() as busy, patch.object(flow, "resolve_idf") as resolve, \
                patch.object(flow.subprocess, "Popen", side_effect=launch):
            busy.bind(("127.0.0.1", 0))
            busy.listen()
            port = busy.getsockname()[1]
            try:
                output = self.run_cli("preview", "--bin", app, "--port", port)
                self.assertNotIn(f":{port}/", output)
                self.assertIn(flow.digest(app), output)
                markers = list(self.out.rglob("preview.sha256"))
                self.assertEqual(len(markers), 1)
                self.assertEqual(markers[0].read_text(), flow.digest(app))
                self.assertFalse((app.parent / "preview.sha256").exists())
                resolve.assert_not_called()
            finally:
                for child in children:
                    child.wait(timeout=5)
