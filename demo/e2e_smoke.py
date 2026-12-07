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
  Then, with NO LLM reachable: a study session on live hints is refused; a full study session
  (practice, 9 tasks in 3 blocks, questionnaires) runs on frozen hints; its log goes through analysis/analyze.py.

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
PORT = 8799        # the test's own relay; 8765 stays free for a real session
CDP_PORT = 9339    # Chrome DevTools Protocol: how this script drives the browser
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
]

RESULTS = []       # (passed?, description) of every check, counted at the end


def check(ok, what):
    """Record one check and print PASS/FAIL for it straight away."""
    RESULTS.append((bool(ok), what))
    print(("PASS " if ok else "FAIL ") + what, flush=True)


def analyze(*logs):
    """Run analysis/analyze.py on the given log files, the same way the team analyses real sessions."""
    return subprocess.run([sys.executable, str(HERE.parent / "analysis" / "analyze.py"), *map(str, logs)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


# ----------------------------------------------------------------------------- browser + relay plumbing
def find_browser():
    for b in BROWSERS:
        if os.path.isabs(b) and Path(b).exists():
            return b
        if not os.path.isabs(b) and shutil.which(b):
            return shutil.which(b)
    sys.exit("Chrome or Edge not found.")


def wait_http(url, seconds=15):
    """Fetch `url`, retrying until the server behind it has started (or `seconds` have passed)."""
    t = time.time()
    while time.time() - t < seconds:
        try:
            return urllib.request.urlopen(url, timeout=2).read()
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"{url} did not answer")


class Page:
    """The browser tab, driven over the DevTools Protocol: call() sends one command, js() runs
    JavaScript inside the app (so the test can read the app's state `S` and press its buttons),
    until() waits for a JavaScript condition to become true."""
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


# ----------------------------------------------------------------------------- part 1: the device loop
async def scenario(page, device):
    """Demo mode, task T1: the simulated device's buttons and dial drive the app, and the app's
    commands reach the device."""
    def key(k):                                     # a key press on the simulated device
        device.stdin.write(k + "\n")
        device.stdin.flush()

    # The app loads: frozen hint ladders from the relay, Python (Pyodide) in the browser, device hello
    await page.until("typeof S !== 'undefined' && S.laddersLoad", what="app script")
    await page.js("await S.laddersLoad; return 1;")
    check(await page.js("return !!S.ladders;"), "frozen ladders served by the relay and loaded")
    await page.until("pyReady", 120, "Python (Pyodide) to load")
    check(True, "Python runs in the browser")
    await page.until("S.deviceSeen && S.device && S.device.fw", 15, "device hello")
    check(await page.js("return S.device.fw;") == "2.0-sim", "device hello: app adopts firmware version and config")

    # Start a demo session on task T1 in condition C (Calibrated: graded hints L1-L4)
    await page.js("""document.querySelector('input[name=mode][value=demo]').checked = true; $('inPid').value = 'E2E';
                     $('selTask').value = 'T1'; $('selCond').value = 'C'; await startSession(); S.confidence = 3; startTask(); return 1;""")
    check(await page.js("return S.active && S.task.id === 'T1' && S.cond === 'C';"), "task T1 starts in condition C")

    # Request on the device -> the first (L1) hint of the frozen ladder appears, and the press is logged
    key("")
    await page.until("S.hints.length === 1 && S.hints[0].status === 'done'", 15, "L1 hint after a device Request")
    check(await page.js("return S.hints[0].text === S.ladders.tasks.T1.English[1];"), "device Request -> frozen L1 hint shown")
    check(await page.js("return S.log.some(r => r.ev === 'button' && r.source === 'esp32' && r.button === 'request');"),
          "button press logged with source esp32")

    # Defer on the device -> the app follows. Then an offer is sent anyway, skipping the app's own check
    # on purpose: the DEVICE must refuse it, because "not now" must hold even if the app gets it wrong.
    key("d")
    await page.until("S.deferUntil > Date.now()", 5, "app to follow the device's Defer")
    check(True, "device Defer -> app is deferred")
    await page.js("sendDevice({ cmd: 'offer', level: 2 }); return 1;")
    await page.until("S.log.some(r => r.ev === 'offer_blocked_by_device')", 5, "device to refuse the offer")
    check(await page.js("return S.log.filter(r => r.ev === 'offer_blocked_by_device').pop().reason;") == "deferred",
          "offer while deferred is refused by the device (reason deferred)")

    # Silence on the device, twice: the app follows it on and off
    key("s")
    await page.until("S.silenced === true", 5, "app to follow the device's Silence")
    check(True, "device Silence -> app is silenced")
    key("s")
    await page.until("S.silenced === false", 5, "Silence off")
    check(True, "device Silence again -> offers back on")

    # A dial reading right after "hello" is the resting position (serial boot), so it must not count;
    # simulate it by stamping a fresh hello, then wait out the settle window before a real turn
    await page.js("S.helloAt = Date.now(); return 1;")
    key("2")
    await page.until("S.log.some(r => r.ev === 'device_dial_on_connect')", 5, "dial reading right after hello")
    check(await page.js("return S.confidence !== 2 && S.log.some(r => r.ev === 'device_dial_on_connect' && r.value === 2);"),
          "dial reading right after hello is logged as the resting position, not used")
    await page.until("Date.now() - S.helloAt > DIAL_SETTLE_MS", 5, "dial settle window")

    # Dial to 4 -> the app's confidence rating becomes 4
    key("4")
    await page.until("S.log.some(r => r.ev === 'confidence' || (r.ev === 'button' && r.button === 'confidence')) || S.confidence === 4", 5, "dial value")
    check(await page.js("return S.confidence;") == 4, "device dial -> confidence 4")

    # Settings changed in the app reach the device, and the device reports back what it now uses
    await page.js("sendDevice({ cmd: 'config', defer_s: 30, pattern: 'single' }); return 1;")
    await page.until("S.device.cfg && S.device.cfg.defer_s === 30", 5, "device to confirm the new config")
    check(await page.js("return S.device.cfg.pattern;") == "single", "live config from the app -> device confirms (defer 30 s, single pulse)")

    # Latency: 10 pings app -> device -> app (the simulated device, so this is not the V1 measurement)
    before = await page.js("return S.rtts.length;")
    await page.js("S.deviceSeen = true; await pingTest(10); return 1;")
    rtts = await page.js(f"return S.rtts.slice({before});")
    check(len(rtts) >= 10, f"latency pings answered: {len(rtts)} round trips, median {sorted(rtts)[len(rtts) // 2] if rtts else '?'} ms (simulated device, not V1)")

    await page.js("finishTask('ended'); return 1;")


# ----------------------------------------------------------------------------- part 2: a full study session
async def study_scenario(page, tmp: Path):
    """A whole study session (practice + 9 measured tasks in 3 blocks + questionnaires) with NO LLM reachable,
    then the exported log goes through analysis/analyze.py.

    Why without an LLM: study sessions use frozen (pre-written, reviewed) hints, so every participant in
    a condition reads the same text and no LLM is needed. This run proves that claim on the real app."""
    check(await page.js("return S.llmOk === false;"), "LLM endpoint is unreachable for this run (frozen hints must not need it)")

    # 1. a study session must refuse to start on live hints
    await page.js("""S.settings.hintSource = 'live'; renderHintSource();
                     if (!$('dlgSession').open) $('dlgSession').showModal();
                     document.querySelector('input[name=mode][value=study]').checked = true; $('inPid').value = 'P02';
                     await startSession(); return 1;""")
    check(await page.js("return $('dlgSession').open && S.log.some(r => r.ev === 'session_blocked');"),
          "study session with Hint source = live is refused")
    await page.js("S.settings.hintSource = 'frozen'; renderHintSource(); return 1;")

    # 2. the full session, clicked through like a participant would
    async def start_task_and_ask(dialog_what, hint_what):
        """Answer the pre-task confidence question (3), start the task and press Request on screen."""
        await page.until("$('dlgTask').open", 5, dialog_what)
        await page.js("$('preConf').children[2].click(); $('btnPreStart').click(); return 1;")
        await page.js("act('request', 'screen'); return 1;")
        await page.until("S.hints.length && !S.generating", 10, hint_what)

    await page.js("await startSession(); return 1;")
    check(await page.js("return $('dlgWelcome').open;"), "study session starts with frozen hints")
    await page.js("$('btnWelcomeGo').click(); return 1;")
    await page.until("$('dlgBackground').open", 5, "background questions")
    await page.js("""document.querySelector('input[name=bg_courses][value=IF100]').click(); $('bg_python_months').value = '6';
        document.querySelector('input[name=bg_ai_use][value=sometimes]').click(); $('btnBgGo').click(); return 1;""")
    await start_task_and_ask("practice pre-task dialog", "practice hint")
    await page.js("finishTask('solved'); return 1;")
    await page.until("$('dlgTransition').open", 5, "transition dialog")
    await page.js("$('btnTransGo').click(); return 1;")

    # The 9 measured tasks. Each must show the frozen hint at the level its condition allows
    # (A = full answer L4, B = one fixed hint L2, C = calibrated, starts at L1), with no LLM.
    for n in range(9):          # Study v3: 3 blocks of 3 tasks, one condition per block
        last_in_block = n % 3 == 2
        await start_task_and_ask(f"pre-task dialog of task {n + 1}", f"hint in task {n + 1}")
        ok = await page.js("const h = S.hints[0]; const want = {A: 4, B: 2, C: 1}[S.cond]; "
                           "return h.status === 'done' && h.level === want && h.text === S.ladders.tasks[S.task.id].English[want];")
        cond = await page.js("return S.task.id + ' ' + S.cond;")
        check(ok, f"task {n + 1} ({cond}): frozen hint at the right level without an LLM")
        if not last_in_block:   # solve two tasks per block with the reviewed fix, give the third one up
            await page.js("editor.setValue(S.ladders.tasks[S.task.id].English[4].split('```')[1].replace(/^python\\n/, '')); await runCode(); return 1;")
            check(await page.js("return S.log.some(r => r.ev === 'task_end' && r.task === S.task.id && r.outcome === 'solved');"),
                  f"task {n + 1}: the frozen L4 fix passes the task's tests")
        else:
            await page.js("finishTask('ended'); return 1;")
        await page.until("$('dlgPost').open", 10, f"post-task dialog after task {n + 1}")
        if last_in_block:   # end of a block: the questionnaires
            await page.js("""document.querySelectorAll('#postAut .scale').forEach((s) => s.children[4].click());
                document.querySelectorAll('#postSus .scale').forEach((s) => s.children[2].click());
                document.querySelectorAll('#postTlx input[type=range]').forEach((r) => { r.value = 40; r.dispatchEvent(new Event('input')); });
                return 1;""")
        await page.js("$('postExplain').value = 'test answer'; $('btnPostSubmit').click(); return 1;")
        if last_in_block and n < 8:   # a break between blocks, not after the last one
            await page.until("$('dlgBreak').open", 5, f"break after block {n // 3 + 1}")
            await page.js("$('btnBreakGo').click(); return 1;")
    await page.until("$('dlgDebrief').open", 5, "debrief dialog")
    await page.js("$('debriefText').value = 'fine'; $('btnDebriefGo').click(); return 1;")
    await page.until("$('dlgDone').open", 5, "session complete dialog")
    check(True, "full study session ran to the end (practice, 9 tasks in 3 blocks, 3 questionnaires, debrief)")

    # 3. export the session log (as the experimenter would) and run the real analysis on it: every
    # measured hint must be frozen, and the session complete with conditions in the planned order
    log = await page.js("return JSON.stringify(S.log);")
    path = tmp / "study_log.json"
    path.write_text(log, encoding="utf-8")
    r = analyze(path)
    rep = r.stdout
    check(r.returncode == 0 and "## 0. Data check: hint source" in rep, "exported log goes through analysis/analyze.py")
    check("frozen · frozen:" in rep and "Live LLM hints" not in rep, "analysis §0: all measured hints frozen, no live hints")
    check("One complete session per participant, in the planned order. ✓" in rep,
          "analysis §0b: one complete session, conditions in the planned order")
    if "## 0b." in rep and "planned order. ✓" not in rep:   # show why
        print(rep[rep.index("## 0b."):rep.find("## 1.")].strip())
    if r.returncode:
        print(r.stderr[-1500:])

    # 4. the browser export and the relay's events.jsonl hold the same events: merged, each counts once,
    # so the statistics (everything from section 1 on) must be exactly the same as for the export alone
    study = [x for x in json.loads(log) if x.get("type") == "log" and x.get("mode") == "study"]
    r2 = analyze(path, tmp / "events.jsonl")

    def statistics(report):
        return report[report.find("## 1."):]
    check(r2.returncode == 0 and f"{len(study)} duplicate(s) counted once" in r2.stdout and statistics(r2.stdout) == statistics(rep),
          f"export + relay log merged: all {len(study)} relay copies matched, same statistics")
    if r2.returncode or f"{len(study)} duplicate(s)" not in r2.stdout:
        print(next((ln for ln in r2.stdout.splitlines() if ln.startswith("Input:")), r2.stderr[-800:]))


# ----------------------------------------------------------------------------- main
async def main_async(args):
    tmp = Path(tempfile.mkdtemp(prefix="e2e_"))
    log_path = tmp / "events.jsonl"     # the test relay logs here, never into demo/events.jsonl
    procs = []                          # every process we start, so `finally` can stop them all
    try:
        # 1. our own relay (demo/server.py) on the test port, with the temporary log file
        procs.append(subprocess.Popen([sys.executable, str(HERE / "server.py"), "--port", str(PORT), "--log", str(log_path)],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT))
        wait_http(f"http://localhost:{PORT}/hints/ladders.json")

        # 2. Chrome/Edge with remote debugging on, then connect to its first tab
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
            # default settings (frozen hints), but an LLM endpoint where nothing listens: hints must still work
            await page.js("localStorage.clear(); localStorage.setItem('cdt_settings', JSON.stringify({ endpoint: 'http://127.0.0.1:9' })); return 1;")
            await page.call("Page.reload")
            await asyncio.sleep(1.5)

            # 3. the simulated ESP32 joins the relay; its stdin is our "keyboard" for its buttons
            device = subprocess.Popen([sys.executable, "-u", str(HERE / "fake_esp32.py"), f"localhost:{PORT}"],
                                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, text=True)
            procs.append(device)
            # 4. the two scenarios; a timeout (RuntimeError) counts as one failed check and ends them
            try:
                await scenario(page, device)
                await page.until("S.llmCheck", 5)           # wait until the app has found out the LLM is unreachable
                await page.js("await S.llmCheck; return 1;")
                await study_scenario(page, tmp)
            except RuntimeError as e:
                check(False, str(e))

        # 5. the relay's own log file: app records (with a frozen hint) and device messages both arrived
        await asyncio.sleep(0.5)
        recs = [json.loads(l) for l in log_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        app_logs = [r for r in recs if r.get("type") == "log"]
        dev = [r for r in recs if r.get("source") == "esp32"]
        ok = bool(app_logs) and any(r.get("ev") == "hint_shown" and r.get("source") == "frozen" for r in app_logs) and bool(dev)
        check(ok, f"relay log file: {len(app_logs)} app records, {len(dev)} device messages")
    finally:
        # stop everything we started (taskkill /T also ends the browser's child processes on Windows)
        for p in reversed(procs):
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            else:
                p.kill()
        time.sleep(0.5)
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [w for ok, w in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)} passed, {len(failed)} failed.")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true", help="show the browser window")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main_async(ap.parse_args())))


if __name__ == "__main__":
    main()
