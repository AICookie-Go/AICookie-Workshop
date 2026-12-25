"""Offline service regressions. Test fixtures never contact a weather server."""
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.m1_play.host import services

URL = "https://api.open-meteo.com/v1/forecast?latitude=30"


class HostServicesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, AICOOKIE_NET_CACHE=tmp.name,
                         AICOOKIE_NET_HOSTS="api.open-meteo.com", AICOOKIE_NET_OFFLINE="0")
        env.start()
        self.addCleanup(env.stop)
        self.service = self.new()

    def new(self, name="a.c"):
        service = services.PlayServices(self.root / name)
        self.addCleanup(service.close)
        return service

    def reply(self, page="page"):
        end = time.monotonic() + 2
        while time.monotonic() < end:
            reply = self.service.before(page, False)
            if reply:
                return reply
            time.sleep(.005)
        self.fail("no response")

    def send(self, number, force=0, url=URL):
        frame = f"Q {number} {force} {url}\np 0 0 1 1\n".encode()
        self.assertEqual(self.service.after("page", frame), b"p 0 0 1 1\n")

    @patch.object(services, "build_opener")
    def test_error_log_omits_url_and_payload(self, opener):
        opener.return_value.open.side_effect = TimeoutError("private text")
        with patch.dict(os.environ, AICOOKIE_NET_DEBUG="1"), patch("sys.stderr", new_callable=io.StringIO) as err:
            self.assertEqual(services.fetch(URL), (-1, b""))
            self.assertEqual(err.getvalue().strip(), "[play_services] TimeoutError")

    def test_policy(self):
        for url in ("http://api.open-meteo.com/", "https://api.open-meteo.com:8443/",
                    "https://api.open-meteo.com.invalid/", "https://api.open-meteo.com@x/",
                    "https://user@api.open-meteo.com", "https://api.open-meteo.com/x\ny",
                    "https://127.0.0.1/", "https://api.open-meteo.com/#fragment"):
            self.assertFalse(services.allowed(url), url)
        self.assertTrue(services.allowed(URL))
        self.assertTrue(services.allowed("https://API.OPEN-METEO.COM:443/"))
        self.assertIsNone(services._NoRedirect().redirect_request(None, None, 302, "", {}, URL))
        with patch.dict(os.environ, AICOOKIE_NET_HOSTS="data.example.org"):
            self.assertFalse(services.allowed(URL))
            self.assertTrue(services.allowed("https://data.example.org/a"))
            self.send(1)
            self.assertEqual(self.reply(), b"N 1 -4 -\n")

    @patch.object(services, "build_opener")
    def test_bad_network_body(self, opener):
        for body, expected in [(b"", -1), (b"\xff", -1), (b"\0", -1),
                               (b"a"*4095, 200), (b"a"*4096, -3)]:
            response = io.BytesIO(body)
            response.status = 200
            response.headers = {}
            opener.return_value.open.return_value = response
            self.assertEqual(services.fetch(URL)[0], expected)
        opener.return_value.open.side_effect = TimeoutError()
        self.assertEqual(services.fetch(URL), (-1, b""))

    @patch.object(services, "build_opener")
    def test_short_http_200_preserves_last_good_value(self, opener):
        for number, data, code in [(1, b"good", 200), (2, b"cut", 201)]:
            response = io.BytesIO(data)
            response.status = 200
            response.headers = {"Content-Length": "4"}
            opener.return_value.open.return_value = response
            self.send(number, force=1)
            self.assertEqual(self.reply(), b"N %d %d 676f6f64\n" % (number, code))

    @patch.object(services, "fetch")
    def test_force_cache_offline_per_url_and_play(self, get):
        get.side_effect = [(200, b"A"), (200, b"B"), (-1, b"")]
        for number, force, expected in [(1, 0, b"200 41"), (2, 0, b"202 41"),
                                        (3, 1, b"200 42"), (4, 1, b"201 42")]:
            self.send(number, force)
            self.assertEqual(self.reply(), b"N %d " % number + expected + b"\n")
        self.assertEqual(get.call_count, 3)
        self.assertEqual([c.args[0] for c in get.call_args_list], [URL]*3)
        os.environ["AICOOKIE_NET_OFFLINE"] = "1"
        self.service = self.new()
        self.send(5)
        self.assertEqual(self.reply(), b"N 5 201 42\n")
        self.send(6, url=URL+"1")
        self.assertEqual(self.reply(), b"N 6 -5 -\n")
        self.service = self.new("b.c")
        self.send(7)
        self.assertEqual(self.reply(), b"N 7 -5 -\n")
        self.assertEqual(get.call_count, 3)

    @patch.object(services, "build_opener")
    def test_timeout_without_cache_and_expired_fallback(self, opener):
        opener.return_value.open.side_effect = TimeoutError()
        self.send(1)
        self.assertEqual(self.reply(), b"N 1 -1 -\n")
        with patch.object(services, "fetch", return_value=(200, b"OK")):
            self.send(2)
            self.assertEqual(self.reply(), b"N 2 200 4f4b\n")
        with patch.object(services, "FRESH_SECONDS", 0):
            self.send(3)
            self.assertEqual(self.reply(), b"N 3 201 4f4b\n")
        self.assertEqual(opener.return_value.open.call_count, 2)

    def test_offline_preview_and_restart(self):
        from tools.m1_play.check_services import check
        report = check(str(self.root), live=False)
        self.assertEqual(report["restart_store"], "PASS")
        self.assertEqual(report["offline_empty"], "PASS")
        self.assertEqual(report["live"], "NOT RUN")

    def test_store_and_damage(self):
        self.assertEqual(self.service.after("p", b"W one 31\nW bad? 62\nW invalid 6\n"), b"")
        self.assertEqual(self.new().before("p", True), b"K one 31\n")
        self.assertEqual(self.new("b.c").before("p", True), b"")
        for n in range(15):
            self.service.after("p", f"W k{n} 41\n".encode())
        self.assertEqual(len(self.new().before("p", True).splitlines()), 10)
        (self.service.folder / "store.json").write_text("{", encoding="ascii")
        (self.service.folder / "http.json").write_text(
            json.dumps({"0"*64: {"at": [], "data": "aabb"}}), encoding="ascii")
        damaged = self.new()
        self.assertFalse(damaged.store)
        self.assertFalse(damaged.cache)

    def test_late_failure_does_not_replace_new_success(self):
        entered, release, returned = threading.Event(), threading.Event(), threading.Event()

        def fetch(url):
            if url == URL:
                entered.set()
                release.wait(2)
                returned.set()
                return -1, b""
            return 200, b"C"

        with patch.object(services, "fetch", fetch):
            self.send(1)
            self.assertTrue(entered.wait(1))
            self.send(2, url=URL+"2")
            self.assertEqual(self.reply(), b"N 2 200 43\n")
            release.set()
            self.assertTrue(returned.wait(1))
            self.assertFalse(self.service.before("page", False))

    def test_stalled_worker_has_a_deadline(self):
        with patch.object(services, "DEADLINE_SECONDS", 0), patch.object(services, "fetch", return_value=(200, b"late")):
            self.send(1)
            self.assertEqual(self.reply(), b"N 1 -1 -\n")
            self.assertFalse(self.service.before("page", False))

    def test_default_port_falls_back_but_explicit_port_fails(self):
        import workbuddy
        with workbuddy.open_server(0) as first:
            busy = first.server_port
            with patch.object(workbuddy, "DEFAULT_PORT", busy), workbuddy.open_server(None) as other:
                self.assertEqual(other.server_address[0], "127.0.0.1")
                self.assertNotEqual(other.server_port, busy)
                with self.assertRaises(OSError):
                    workbuddy.open_server(busy)


class WindowsPortTests(unittest.TestCase):
    def test_exclusive_before_bind(self):
        import socket
        import workbuddy
        from unittest.mock import Mock
        events = []
        server = object.__new__(workbuddy.PreviewServer)
        server.socket = Mock()
        server.socket.setsockopt.side_effect = lambda *args: events.append(args)
        with patch.object(workbuddy, "WINDOWS", True), \
                patch.object(socket, "SO_EXCLUSIVEADDRUSE", -5, create=True), \
                patch.object(workbuddy.HTTPServer, "server_bind", side_effect=lambda: events.append("bind")):
            server.server_bind()
        self.assertEqual(events, [(socket.SOL_SOCKET, -5, 1), "bind"])
        self.assertEqual(workbuddy.PreviewServer.allow_reuse_address, not workbuddy.WINDOWS)
        self.assertFalse(workbuddy.PreviewServer.allow_reuse_port)

    def test_default_windows_busy_codes_only(self):
        import workbuddy
        for code in (10048, 10013, 10049):
            error = OSError("bind")
            error.winerror = code
            with patch.object(workbuddy, "WINDOWS", True), \
                    patch.object(workbuddy, "PreviewServer", side_effect=[error, "ok"]) as server:
                if code == 10049:
                    with self.assertRaises(OSError):
                        workbuddy.open_server(None)
                else:
                    self.assertEqual(workbuddy.open_server(None), "ok")
                    server.assert_called_with(("127.0.0.1", 0), workbuddy.Preview)
            with patch.object(workbuddy, "WINDOWS", True), \
                    patch.object(workbuddy, "PreviewServer", side_effect=error) as server:
                with self.assertRaises(OSError):
                    workbuddy.open_server(56997)
                self.assertEqual(server.call_count, 1)

    def test_flow_free_port_uses_exclusive_addruse_on_windows(self):
        import socket
        from unittest.mock import Mock
        sys.path.insert(0, str(ROOT / "tools/m1_play"))
        import flow
        mock_sock = Mock()
        mock_sock.__enter__ = Mock(return_value=mock_sock)
        mock_sock.__exit__ = Mock(return_value=False)
        mock_sock.getsockname.return_value = ("127.0.0.1", 56997)
        with patch.object(flow, "WINDOWS", True), \
                patch.object(socket, "SO_EXCLUSIVEADDRUSE", -5, create=True), \
                patch.object(flow.socket, "socket", return_value=mock_sock):
            self.assertEqual(flow.free_port(56997), 56997)
        mock_sock.setsockopt.assert_called_once_with(socket.SOL_SOCKET, -5, 1)
        mock_sock.bind.assert_called_once_with(("127.0.0.1", 56997))


if __name__ == "__main__":
    unittest.main()
