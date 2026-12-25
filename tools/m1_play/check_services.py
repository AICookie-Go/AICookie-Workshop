"""Probe connected.c through the original simulator protocol, offline unless --live."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = "examples/original/connected.c"
A, B, LEFT, RIGHT = 1, 2, 16, 32


@contextmanager
def preview(folder, offline):
    env = dict(os.environ, AICOOKIE_NET_CACHE=folder, AICOOKIE_NET_DEBUG="1",
               AICOOKIE_NET_OFFLINE="1" if offline else "0")
    cmd = [sys.executable, "workbuddy.py", EXAMPLE, "--port", "0", "--no-open"]
    with subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE) as proc:
        try:
            url = proc.stdout.readline().decode().strip()
            if not re.fullmatch(r"http://127\.0\.0\.1:\d+/", url):
                raise RuntimeError("本地试玩启动失败，请检查 Python、C 编译器与终端输出")
            yield Probe(url)
        finally:
            if proc.poll() is None:
                if os.name == "nt":
                    proc.terminate()
                else:
                    proc.send_signal(signal.SIGINT)
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


class Probe:
    def __init__(self, url):
        self.local = build_opener(ProxyHandler({}))
        with self.local.open(url + "instance", timeout=3) as r:
            instance = r.read().decode()
        self.endpoint = url + "tick"
        self.headers = {"Origin": url.rstrip("/"), "X-Preview": "1",
                        "X-Page": "services-probe", "X-Instance": instance}
        self.start = time.monotonic()

    def tick(self, key=0, reset=False):
        ms = int((time.monotonic() - self.start) * 1000)
        body = f"{ms} {key} {key} {int(reset)}".encode()
        with self.local.open(Request(self.endpoint, body, self.headers), timeout=10 if reset else 3) as r:
            lines = r.read().decode("ascii").splitlines()
        if any(s.startswith(("Q ", "W ")) for s in lines):
            raise RuntimeError("宿主协议泄露了网络或存档命令")
        if not any(s.startswith("p ") for s in lines):
            return []
        return [s.split(" ", 5)[-1] for s in lines if s.startswith("t ")]

    @staticmethod
    def expect(texts, *expected):
        if not all(s in texts for s in expected):
            raise RuntimeError(f"预期 {expected}，实际 {texts}")

    def request(self, key, city, status):
        self.expect(self.tick(key), city, "LOADING", "NO READING")
        deadline = time.monotonic() + 18
        while time.monotonic() < deadline:
            time.sleep(0.04)
            texts = self.tick()
            if not texts or "LOADING" in texts:
                continue
            self.expect(texts, city, status)
            if status == "OFFLINE / EMPTY":
                self.expect(texts, "NO READING")
                return None
            for line in texts:
                if re.fullmatch(r"TEMP  -?\d+\.\d C", line):
                    return line
            raise RuntimeError(f"没有有效的温度读数，实际 {texts}")
        raise RuntimeError(f"{city} 等待 {status} 超时")


def check(folder, live):
    report = {"host_protocol": "PASS", "browser": "NOT RUN", "device": "NOT RUN",
              "live": "NOT RUN", "cache": "NOT RUN", "force": "NOT RUN", "stale": "NOT RUN"}
    with preview(folder, offline=not live) as sim:
        sim.expect(sim.tick(reset=True), "BEIJING", "READY", "DEFAULT")
        if live:
            first = sim.request(RIGHT, "SHANGHAI", "LIVE")
            if sim.request(A, "SHANGHAI", "CACHE") != first:
                raise RuntimeError("同一 URL 的缓存读数与首次请求不符")
            refreshed = sim.request(B, "SHANGHAI", "LIVE")
            report.update(live=first, cache="PASS", force=refreshed)
        else:
            sim.request(RIGHT, "SHANGHAI", "OFFLINE / EMPTY")
    # Restart the entire simulator. It can now read only this probe's private files.
    with preview(folder, offline=True) as sim:
        sim.expect(sim.tick(reset=True), "SHANGHAI", "READY", "RESTORED")
        if live:
            if sim.request(A, "SHANGHAI", "OFFLINE / STALE") != refreshed:
                raise RuntimeError("重启后读数与强制刷新结果不符")
            report["stale"] = "PASS"
        sim.request(LEFT, "BEIJING", "OFFLINE / EMPTY")
        sim.request(B, "BEIJING", "OFFLINE / EMPTY")
    report.update(restart_store="PASS", offline_empty="PASS")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="允许向 Open-Meteo 发送真实 HTTPS 请求")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            print(json.dumps(check(tmp, args.live), indent=2))
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(f"联网示例联调未通过。{exc}")
