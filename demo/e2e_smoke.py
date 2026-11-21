"""End-to-end smoke test: app <-> relay <-> (simulated) ESP32, in a headless browser.

    python demo/e2e_smoke.py              # uses the simulated ESP32 (demo/fake_esp32.py)
    python demo/e2e_smoke.py --show       # same, with a visible browser window

Run it before a rehearsal, a demo or a study day. It starts its OWN relay on port 8799 with a
temporary log file (so test records never end up in demo/events.jsonl), opens the app in Chrome or
Edge, connects the simulated device and checks the whole loop:
  device hello -> app adopts firmware/config; Request on the device -> frozen L1 hint on screen;
  Defer / Silence on the device -> app state follows; an offer while deferred is refused BY THE DEVICE;
  dial -> confidence; live config from the app -> device confirms; latency pings answered;
  every app log record also reaches the relay's log file.

With the real board instead: run `python demo/server.py`, connect the ESP32 and use the V1-V5
procedure in docs/EVALUATION_PROTOCOL.md section 5.3. This script only proves that the software
side is ready.

Needs: pip install websockets; Chrome or Edge; internet for Pyodide (CDN) on the first load.
"""

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets

HERE = Path(__file__).resolve().parent
PORT = 8799
CDP_PORT = 9339
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
]


def find_browser():
    for b in BROWSERS:
        if os.path.isabs(b) and Path(b).exists():
            return b
        if not os.path.isabs(b) and shutil.which(b):
            return shutil.which(b)
    sys.exit("Chrome or Edge not found.")


def wait_http(url, seconds=15):
    t = time.time()
    while time.time() - t < seconds:
        try:
            return urllib.request.urlopen(url, timeout=2).read()
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"{url} did not answer")


class Page:
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    async def call(self, method, **params):
        self.n += 1
        i = self.n
        await self.ws.send(json.dumps({"id": i, "method": method, "params": params}))
        while True:
            m = json.loads(await self.ws.recv())
            if m.get("id") == i:
                return m

    async def js(self, expr):
        r = await self.call("Runtime.evaluate", expression=f"(async () => {{ {expr} }})()", awaitPromise=True, returnByValue=True)
        res = r.get("result", {})
        if "exceptionDetails" in res:
            raise RuntimeError(res["exceptionDetails"].get("exception", {}).get("description", str(res["exceptionDetails"]))[:500])
        return res.get("result", {}).get("value")

    async def until(self, cond, seconds=20, what=""):
        t = time.time()
        while time.time() - t < seconds:
            if await self.js(f"return !!({cond});"):
                return True
            await asyncio.sleep(0.2)
        raise RuntimeError(f"timeout waiting for {what or cond}")


async def scenario(page, device, results):
    def check(ok, what):
        results.append((bool(ok), what))
        print(("PASS " if ok else "FAIL ") + what, flush=True)

    def key(k):                                     # a key press on the simulated device
        device.stdin.write(k + "\n")
        device.stdin.flush()

    await page.until("typeof S !== 'undefined' && S.laddersLoad", what="app script")
    await page.js("await S.laddersLoad; return 1;")
    check(await page.js("return !!S.ladders;"), "frozen ladders served by the relay and loaded")
    await page.until("pyReady", 120, "Python (Pyodide) to load")
    check(True, "Python runs in the browser")
    await page.until("S.deviceSeen && S.device && S.device.fw", 15, "device hello")
    check(await page.js("return S.device.fw;") == "2.0-sim", "device hello: app adopts firmware version and config")

    await page.js("""document.querySelector('input[name=mode][value=demo]').checked = true; $('inPid').value = 'E2E';
                     $('selTask').value = 'T1'; $('selCond').value = 'C'; await startSession(); S.confidence = 3; startTask(); return 1;""")
    check(await page.js("return S.active && S.task.id === 'T1' && S.cond === 'C';"), "task T1 starts in condition C")

    key("")                                         # Request on the device
    await page.until("S.hints.length === 1 && S.hints[0].status === 'done'", 15, "L1 hint after a device Request")
    check(await page.js("return S.hints[0].text === S.ladders.tasks.T1.English[1];"), "device Request -> frozen L1 hint shown")
    check(await page.js("return S.log.some(r => r.ev === 'button' && r.source === 'esp32' && r.button === 'request');"),
          "button press logged with source esp32")

    key("d")                                        # Defer on the device
    await page.until("S.deferUntil > Date.now()", 5, "app to follow the device's Defer")
    check(True, "device Defer -> app is deferred")
    await page.js("sendDevice({ cmd: 'offer', level: 2 }); return 1;")   # bypass the app's own check on purpose
    await page.until("S.log.some(r => r.ev === 'offer_blocked_by_device')", 5, "device to refuse the offer")
    check(await page.js("return S.log.filter(r => r.ev === 'offer_blocked_by_device').pop().reason;") == "deferred",
          "offer while deferred is refused by the device (reason deferred)")

    key("s")                                        # Silence on the device
    await page.until("S.silenced === true", 5, "app to follow the device's Silence")
    check(True, "device Silence -> app is silenced")
    key("s")
    await page.until("S.silenced === false", 5, "Silence off")
    check(True, "device Silence again -> offers back on")

    key("4")                                        # dial
    await page.until("S.log.some(r => r.ev === 'confidence' || (r.ev === 'button' && r.button === 'confidence')) || S.confidence === 4", 5, "dial value")
    check(await page.js("return S.confidence;") == 4, "device dial -> confidence 4")

    await page.js("sendDevice({ cmd: 'config', defer_s: 30, pattern: 'single' }); return 1;")
    await page.until("S.device.cfg && S.device.cfg.defer_s === 30", 5, "device to confirm the new config")
    check(await page.js("return S.device.cfg.pattern;") == "single", "live config from the app -> device confirms (defer 30 s, single pulse)")

    before = await page.js("return S.rtts.length;")
    await page.js("S.deviceSeen = true; await pingTest(10); return 1;")
    rtts = await page.js(f"return S.rtts.slice({before});")
    check(len(rtts) >= 10, f"latency pings answered: {len(rtts)} round trips, median {sorted(rtts)[len(rtts) // 2] if rtts else '?'} ms (simulated device, not V1)")

    await page.js("finishTask('ended'); return 1;")


async def main_async(args):
    tmp = Path(tempfile.mkdtemp(prefix="e2e_"))
    log_path = tmp / "events.jsonl"
    procs = []
    results = []
    try:
        procs.append(subprocess.Popen([sys.executable, str(HERE / "server.py"), "--port", str(PORT), "--log", str(log_path)],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT))
        wait_http(f"http://localhost:{PORT}/hints/ladders.json")
        browser = [find_browser(), f"--remote-debugging-port={CDP_PORT}", f"--user-data-dir={tmp / 'profile'}",
                   "--no-first-run", "--no-default-browser-check", "about:blank"]
        if not args.show:
            browser.insert(1, "--headless=new")
        procs.append(subprocess.Popen(browser, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        pages = json.loads(wait_http(f"http://127.0.0.1:{CDP_PORT}/json/list"))
        url = [p for p in pages if p["type"] == "page"][0]["webSocketDebuggerUrl"]
        async with websockets.connect(url, max_size=2 ** 26) as ws:
            page = Page(ws)
            await page.call("Page.navigate", url=f"http://localhost:{PORT}/")
            await asyncio.sleep(1.5)
            await page.js("localStorage.clear(); return 1;")              # default settings (frozen hints)
            await page.call("Page.reload")
            await asyncio.sleep(1.5)
            device = subprocess.Popen([sys.executable, "-u", str(HERE / "fake_esp32.py"), f"localhost:{PORT}"],
                                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, text=True)
            procs.append(device)
            try:
                await scenario(page, device, results)
            except RuntimeError as e:
                results.append((False, str(e)))
                print("FAIL " + str(e))
        await asyncio.sleep(0.5)
        recs = [json.loads(l) for l in log_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        app_logs = [r for r in recs if r.get("type") == "log"]
        dev = [r for r in recs if r.get("source") == "esp32"]
        ok = bool(app_logs) and any(r.get("ev") == "hint_shown" and r.get("source") == "frozen" for r in app_logs) and bool(dev)
        results.append((ok, f"relay log file: {len(app_logs)} app records, {len(dev)} device messages"))
        print(("PASS " if ok else "FAIL ") + results[-1][1])
    finally:
        for p in reversed(procs):
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            else:
                p.kill()
        time.sleep(0.5)
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [w for ok, w in results if not ok]
    print(f"\n{len(results) - len(failed)} passed, {len(failed)} failed.")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true", help="show the browser window")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main_async(ap.parse_args())))


if __name__ == "__main__":
    main()
