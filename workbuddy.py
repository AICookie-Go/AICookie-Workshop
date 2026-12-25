"""Workshop preview with opt-in host services. Only run reviewed, trusted native code."""
import argparse
import os
import socket
import uuid
from collections import OrderedDict
import shutil
import subprocess
import tempfile
import errno
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

if __name__ == "__main__" and sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from tools.host_cc import host_command
from tools.play_features import uses_services

ROOT = Path(__file__).resolve().parent / "tools/m1_play"
HOST = ROOT / "host"
FILES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/preview.js": ("preview.js", "text/javascript"),
         "/m1-front.png": ("m1-front.png", "image/png")}


def read_frame(stream):
    """Read exactly one frame, including when the native driver emits CRLF."""
    output = bytearray()
    while len(output) < 4 * 1024 * 1024:
        line = stream.readline(1024)
        if not line:
            break
        if line in (b".\n", b".\r\n"):
            return output.replace(b"\r\n", b"\n")
        output.extend(line)
    return None


class Preview(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, mime="text/plain"):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/instance":
            return self.reply(self.server.instance.encode())
        if self.path not in FILES:
            return self.send_error(404)
        name, mime = FILES[self.path]
        data = (HOST / name).read_bytes()
        if name == "index.html" and self.server.services:
            data = data.replace(b'<main data-runtime="browser">', b'<main data-runtime="browser" data-services>')
        self.reply(data, mime)

    def do_POST(self):
        if (self.path != "/tick" or self.headers.get("Origin") != self.server.origin
                or self.headers.get("X-Preview") != "1"):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 40:
                raise ValueError
            ms, held, pressed, reset = map(int, self.rfile.read(size).split())
            if not (0 <= ms < 2**32 and 0 <= held <= 255 and
                    0 <= pressed <= 255 and reset in (0, 1)):
                raise ValueError
        except (TypeError, ValueError):
            return self.send_error(400)
        # Each page owns a separate C state and incremental framebuffer.
        if self.headers.get("X-Instance") != self.server.instance:
            return self.send_error(409)
        key = self.headers.get("X-Page", "")
        if not key.isascii() or not 1 <= len(key) <= 48:
            return self.send_error(400)
        games = self.server.games
        services = self.server.services
        if reset:
            if key in games:
                stop(games.pop(key))
            if len(games) >= 4:
                old, proc = games.popitem(last=False)
                stop(proc)
                if services:
                    services.drop(old)
            games[key] = subprocess.Popen([str(self.server.exe)], cwd=self.server.exe.parent,
                                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        if key not in games:
            return self.send_error(410)
        games.move_to_end(key)
        proc = games[key]
        if proc.poll() is not None:
            return self.send_error(500)
        try:
            if services:
                proc.stdin.write(services.before(key, reset))
            proc.stdin.write(f"{ms} {held} {pressed} {reset}\n".encode())
            proc.stdin.flush()
            output = read_frame(proc.stdout)
        except OSError:
            output = None
        if output is not None:
            return self.reply(services.after(key, output) if services else output)
        stop(games.pop(key))
        if services:
            services.drop(key)
        self.send_error(500)


def stop(proc):
    if proc.poll() is None:
        proc.kill()
    proc.wait()
    proc.stdin.close()
    proc.stdout.close()


DEFAULT_PORT = 56997


WINDOWS = sys.platform == "win32"


class PreviewServer(HTTPServer):
    # Windows SO_REUSEADDR permits multiple listeners on the same live port.
    allow_reuse_address = not WINDOWS
    allow_reuse_port = False

    def server_bind(self):
        if WINDOWS:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def open_server(port):
    try:
        return PreviewServer(("127.0.0.1", DEFAULT_PORT if port is None else port), Preview)
    except OSError as exc:
        busy = exc.errno == errno.EADDRINUSE or (
            WINDOWS and getattr(exc, "winerror", None) in (10048, 10013))
        if port is not None or not busy:
            raise
        return PreviewServer(("127.0.0.1", 0), Preview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()
    cc = (shutil.which(os.environ["CC"]) if os.getenv("CC") else
          shutil.which("cc") or shutil.which("clang") or shutil.which("gcc"))
    if not cc or not args.source.is_file() or args.source.suffix != ".c":
        parser.error("需要本机 C 编译器和可信的 .c 文件，见 WORKBUDDY.md")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / ("play.exe" if os.name == "nt" else "play")
        subprocess.run([*host_command(os.path.abspath(cc)), "-std=c11", "-O2", "-I", str(ROOT / "open"),
                        str(HOST / "driver.c"), str(args.source.resolve()),
                        "-o", str(exe), "-lm"], check=True, cwd=tmp)
        try:
            server = open_server(args.port)
        except (OSError, OverflowError):
            parser.error("端口不可用，请核对原预览进程，或用 --port 0 选择空闲端口")
        with server:
            server.instance = uuid.uuid4().hex
            server.games = OrderedDict()
            server.services = None
            if uses_services(args.source.read_bytes()):
                from tools.m1_play.host.services import PlayServices
                server.services = PlayServices(args.source)
            server.exe = exe
            server.origin = f"http://127.0.0.1:{server.server_port}"
            try:
                print(server.origin + "/", flush=True)
                if not args.no_open:
                    webbrowser.open(server.origin + "/")
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                if server.services:
                    server.services.close()
                for game in server.games.values():
                    stop(game)


if __name__ == "__main__":
    main()
