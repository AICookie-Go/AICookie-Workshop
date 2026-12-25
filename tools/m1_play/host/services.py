"""Opt-in play_services.h backend for trusted native previews, Python 3.9+."""
from collections import OrderedDict
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

LIVE, STALE, CACHE = 200, 201, 202
ERROR, TOO_LARGE, DENIED, OFFLINE = -1, -3, -4, -5
MAX_BODY = 4095
FRESH_SECONDS = 300
DEADLINE_SECONDS = 12
MAX_CACHE = 16
KEY = re.compile(r"[a-zA-Z0-9_]{1,23}")
VALUE = re.compile(r"(?:[a-fA-F0-9]{2}){1,511}")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def allowed(url):
    if not re.fullmatch(r"[!-~]{1,511}", url) or "#" in url or "\\" in url:
        return False
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    hosts = os.environ.get("AICOOKIE_NET_HOSTS", "api.open-meteo.com")
    return (parts.scheme == "https" and parts.hostname is not None
            and parts.netloc.lower() in (parts.hostname, parts.hostname + ":443")
            and parts.hostname in {h.strip().lower() for h in hosts.split(",")})


def _failure(reason, code=ERROR):
    # Keep URLs, request data and exception text out of shared diagnostics.
    if os.environ.get("AICOOKIE_NET_DEBUG") == "1":
        print(f"[play_services] {reason}", file=sys.stderr, flush=True)
    return code, b""


def fetch(url):
    """Only public, small text GETs. Never forward a redirected request."""
    try:
        req = Request(url, headers={"User-Agent": "AICookie-M1/preview",
                                    "Cache-Control": "no-cache"})
        with build_opener(_NoRedirect()).open(req, timeout=8) as response:
            if response.status != 200:
                return _failure(f"HTTP {response.status}")
            length = response.headers.get("Content-Length")
            if length is not None and int(length) > MAX_BODY:
                return TOO_LARGE, b""
            data = response.read(MAX_BODY + 1)
            # A sized read can return a short body on truncated connections.
            if length is not None and len(data) != int(length):
                return _failure("incomplete response")
        if len(data) > MAX_BODY:
            return TOO_LARGE, b""
        if not data or b"\0" in data:
            return _failure("invalid text response")
        data.decode("utf-8")
        return LIVE, data
    except HTTPError as exc:
        exc.close()
        return _failure(f"HTTP {exc.code}", DENIED if 300 <= exc.code < 400 else ERROR)
    except (OSError, HTTPException, ValueError) as exc:
        return _failure(type(getattr(exc, "reason", exc)).__name__)


def _load(path, limit):
    try:
        with path.open("rb") as stream:
            data = stream.read(limit + 1)
        if len(data) <= limit:
            obj = json.loads(data)
            if isinstance(obj, dict):
                return obj
    except (OSError, ValueError, RecursionError):
        pass
    return {}


def _save(path, obj):
    tmp = None
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as stream:
            tmp = Path(stream.name)
            json.dump(obj, stream, separators=(",", ":"))
        tmp.replace(path)
    except OSError:
        _failure("local cache not writable, using memory only")
        # Read-only home: keep this session usable with in-memory state.
        if tmp:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass


class PlayServices:
    """One namespace per play, one current request and reply per preview page."""

    def __init__(self, source):
        # Keep workshop data with the activity. Offline checks pass an isolated root.
        default = Path(os.environ.get("AICOOKIE_WORKSHOP_HOME", Path(__file__).resolve().parents[3] / ".aicookie"))
        base = Path(os.environ.get("AICOOKIE_NET_CACHE", default / "play-services"))
        if base.is_symlink() or base.resolve() != base.absolute().parent.resolve() / base.name:
            raise ValueError("存档路径不能是链接")
        self.folder = base / hashlib.sha256(str(source.resolve()).encode()).hexdigest()
        if self.folder.is_symlink() or any((self.folder / name).is_symlink() for name in ("store.json", "http.json")):
            raise ValueError("作品存档不能是链接")
        self.store = {}
        for k, v in _load(self.folder / "store.json", 12000).items():
            if KEY.fullmatch(k) and isinstance(v, str) and VALUE.fullmatch(v) and len(self.store) < 10:
                self.store[k] = v
        self.cache = OrderedDict()
        for key, item in _load(self.folder / "http.json", 140000).items():
            if not re.fullmatch(r"[0-9a-f]{64}", key) or not isinstance(item, dict):
                continue
            at, data = item.get("at"), item.get("data")
            if (isinstance(at, (int, float)) and 0 < at <= time.time()
                    and isinstance(data, str) and re.fullmatch(r"(?:[0-9a-f]{2}){1,4095}", data)
                    and len(self.cache) < MAX_CACHE):
                try:
                    body = bytes.fromhex(data)
                    body.decode("utf-8")
                except ValueError:
                    continue
                if b"\0" not in body:
                    self.cache[key] = item

        self.cv = threading.Condition()
        self.jobs = OrderedDict()
        self.latest = {}
        self.replies = {}
        self.started = self.closed = False

    def drop(self, page):
        with self.cv:
            self.jobs.pop(page, None)
            self.latest.pop(page, None)
            self.replies.pop(page, None)

    def close(self):
        with self.cv:
            self.closed = True
            self.latest.clear()
            self.jobs.clear()
            self.replies.clear()
            self.cv.notify_all()

    def before(self, page, reset):
        if reset:
            self.drop(page)
            return "".join(f"K {k} {v}\n" for k, v in self.store.items()).encode("ascii")
        with self.cv:
            job = self.latest.get(page)
            if job and time.monotonic() >= job[3]:
                # A slow DNS lookup can outlast the socket timeout. Settle the
                # page independently, and ignore any later worker completion.
                self.jobs.pop(page, None)
                del self.latest[page]
                _failure("deadline exceeded")
                cached = self.cache.get(hashlib.sha256(job[2].encode("ascii")).hexdigest())
                if cached and allowed(job[2]):
                    return f"N {job[0]} {STALE} {cached['data']}\n".encode()
                return f"N {job[0]} {ERROR} -\n".encode()
            return self.replies.pop(page, b"")

    def after(self, page, frame):
        """Consume service messages locally. Never forward URLs or saves to JS."""
        if not frame.startswith((b"Q ", b"W ")) and b"\nQ " not in frame and b"\nW " not in frame:
            return frame
        visible = bytearray()
        dirty = False
        for line in frame.splitlines(keepends=True):
            if line.startswith(b"Q "):
                match = re.fullmatch(rb"Q ([0-9]{1,10}) ([01]) ([!-~]{1,511})\n", line)
                if match:
                    self._queue(page, match[1].decode(), match[2] == b"1", match[3].decode())
            elif line.startswith(b"W "):
                key, _, value = line[2:].decode("ascii", "replace").rstrip("\n").partition(" ")
                if (KEY.fullmatch(key) and VALUE.fullmatch(value)
                        and (key in self.store or len(self.store) < 10)):
                    self.store[key] = value
                    dirty = True
            else:
                visible.extend(line)
        if dirty:
            _save(self.folder / "store.json", self.store)
        return visible

    def _queue(self, page, request_id, force, url):
        with self.cv:
            self.replies.pop(page, None)
            # Preview owns at most four pages. Coalesce repeated presses in place.
            deadline = time.monotonic() + DEADLINE_SECONDS
            self.jobs[page] = self.latest[page] = (request_id, force, url, deadline)
            if not self.started:
                self.started = True
                for _ in range(2):
                    threading.Thread(target=self._run, daemon=True).start()
            self.cv.notify()

    def _run(self):
        while True:
            with self.cv:
                self.cv.wait_for(lambda: self.closed or self.jobs)
                if self.closed:
                    return
                page, job = self.jobs.popitem(last=False)
                request_id, force, url, deadline = job
                key = hashlib.sha256(url.encode("ascii")).hexdigest()
                cached = self.cache.get(key)
            status, body = self._request(url, force, cached)
            with self.cv:
                # Reset and quick switches can reuse IDs. Check the job itself.
                if self.latest.get(page) is not job:
                    continue
                if time.monotonic() >= deadline:
                    continue  # before() will deliver a timeout or stale fallback.
                del self.latest[page]
                self.replies[page] = f"N {request_id} {status} {body.hex() or '-'}\n".encode()
                if status == LIVE:
                    self.cache[key] = {"at": time.time(), "data": body.hex()}
                    self.cache.move_to_end(key)
                    if len(self.cache) > MAX_CACHE:
                        self.cache.popitem(last=False)
                    _save(self.folder / "http.json", self.cache)

    @staticmethod
    def _request(url, force, cached):
        if not allowed(url):
            return DENIED, b""
        if os.environ.get("AICOOKIE_NET_OFFLINE") == "1":
            status, body = OFFLINE, b""
        elif cached and not force and 0 <= time.time() - cached["at"] < FRESH_SECONDS:
            return CACHE, bytes.fromhex(cached["data"])
        else:
            status, body = fetch(url)
        if cached and status in (ERROR, OFFLINE):
            return STALE, bytes.fromhex(cached["data"])
        return status, body
