# Demo Portability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The boxed ESP32 demo runs on any Windows PC with one double-click (no COM number), and the Free-demo T1 task shows pre-written L1–L4 help when the LLM is missing.

**Architecture:** `serial_bridge.py` gains USB-ID port discovery and a reconnect loop (relay first, then serial); `start_demo.bat` checks Python/packages and starts server + bridge + browser; `app.html` gets a `fallback` ladder on T1 that `generateHint` uses only outside study mode when the LLM is not ready or fails.

**Tech Stack:** Python 3.9+ (pyserial 3.5, websockets ≥ 13), Windows batch, vanilla JS in `demo/app.html`, pytest, `node --test`.

**Spec:** `docs/superpowers/specs/2026-12-01-demo-portability-design.md`

## Global Constraints

- No firmware change, no flashing.
- `python demo/serial_bridge.py COM11` (explicit port) keeps working; optional 2nd arg = relay URL (default `ws://localhost:8765`).
- Port priority: CP210x `10C4:EA60` → CH340 `1A86:7523`, `1A86:55D4` → Espressif native `303A:*`.
- Study mode behaviour of `generateHint` unchanged (`hint_unavailable` when no LLM and no `canned`).
- Fallback hints logged with `model: "fallback"`; hint card shows `pre-written (LLM offline)`.
- Existing JSON recovery (`extract_json_event`) and echo lock (`device_on_ws`) unchanged.
- Test commands: `python -m pytest tests -q`, `node --test tests/*.test.mjs`.

## Review Focus

1. Cable pulled mid-demo (serial read raises) → bridge must not exit; waits and reconnects, also on a different COM. → Task 1 `test_bridge_raises_serial_error_and_cancels_ws_side`.
2. `server.py` not started yet / restarted → bridge retries the relay instead of crashing. → Task 1 `test_bridge_raises_connection_error_when_relay_closes`.
3. Arduino Serial Monitor holds the port (Access denied) → clear message + retry, not a traceback. → Task 1 (open error path, manual check).
4. Ollama running but generation fails (model missing / HTTP error) in Free demo → fallback, not an error card. → Task 3 `fallback when the LLM request fails`.
5. Lab PC with old Python (3.8/3.9) → `str | None` annotations must not crash; bat refuses < 3.9 with a message. → Task 1 (`from __future__ import annotations`), Task 2.

---

### Task 1: Bridge port discovery + reconnect

**Files:**
- Modify: `demo/serial_bridge.py`
- Test: `tests/test_serial_bridge.py` (create; load module with `importlib.util.spec_from_file_location`)

**Interfaces (produces):**
- `parse_args(argv: list[str]) -> tuple[str | None, str]` → `(port_or_None, relay_url)`
- `esp32_candidates(ports) -> list[str]` — `ports` items have `.device`, `.vid`, `.pid`; ordered by chip priority, then list order.
- `async bridge(ser, ws) -> None` — runs `serial_to_ws` + `ws_to_serial`; raises the serial error if the serial side fails; raises `ConnectionError` if the relay side ends; cancels the other side.
- `async main(argv)` — loop: connect relay (retry 2 s on `OSError`/`ConnectionClosed`) → find/open port (retry 2 s) → `bridge` → on `SerialException` close and wait for the port again.

- [ ] **Step 1: Write failing tests** — `test_prefers_cp210x_then_ch340_then_espressif` (ports CH340 COM3, Bluetooth COM4 vid None, CP210x COM11, Espressif 303A:1001 COM9 → `["COM11", "COM3", "COM9"]`), `test_no_usb_ids_means_no_candidates` (→ `[]`), `test_parse_args` (`[]` → `(None, "ws://localhost:8765")`; `["COM7"]`; `["COM7", "ws://10.0.0.2:8765"]`), `test_bridge_raises_serial_error_and_cancels_ws_side` (fake ser whose `readline` raises `serial.SerialException`; fake ws whose `__aiter__` blocks → `pytest.raises(SerialException)`), `test_bridge_raises_connection_error_when_relay_closes` (fake ser `readline` returns `b""`; ws async-iterates nothing → `pytest.raises(ConnectionError)`).
- [ ] **Step 2: Run** `python -m pytest tests/test_serial_bridge.py -q` → FAIL (`parse_args` missing; module import also reads `sys.argv`).
- [ ] **Step 3: Implement** in `demo/serial_bridge.py`: `from __future__ import annotations`; move argv parsing into `parse_args`; `esp32_candidates` via a `(vid, pid|None)` priority table; `open_serial(port)` (blocking: open 115200/timeout 0.5, sleep 0.8, send `transport serial`, sleep 0.2, send `set dial 1`, reset `device_on_ws`); `bridge` via `asyncio.wait(FIRST_COMPLETED)`; `main` loop as above, printing: waiting-for-ESP32 (once, with seen ports), chosen port (+ others if several), open error hint "close Arduino Serial Monitor", relay-unreachable hint "is server.py running?". Update docstring: port argument optional.
- [ ] **Step 4: Run** `python -m pytest tests -q` → all pass (33 + 5).
- [ ] **Step 5: Commit** `serial_bridge: find the ESP32 port by USB id and reconnect`.

### Task 2: One-click launcher + docs

**Files:**
- Create: `demo/start_demo.bat`
- Modify: `demo/README.md:18` (COM5 → optional port, mention `start_demo.bat`), `docs/pp2_rehber.html:423` (`serial_bridge.py COM11` → `serial_bridge.py`, add "başka bilgisayar: `demo/start_demo.bat`")

- [ ] **Step 1: Write `start_demo.bat`** — `cd /d "%~dp0"`; pick `py -3` else `python` where `sys.version_info >= (3, 9)`; else print python.org link + `pause` + exit 1; if `import websockets.asyncio.server, serial` fails → `pip install --user "websockets>=13" pyserial` (on failure: message + pause); `start "Relay" cmd /k <py> server.py`; wait 2 s; `start "USB bridge" cmd /k <py> serial_bridge.py`; wait 1 s; `start "" http://localhost:8765/`.
- [ ] **Step 2: Verify** — run it; expect two windows (`App: http://localhost:8765/`, `Relay connected` …) and the browser tab.
- [ ] **Step 3: Update the two docs.**
- [ ] **Step 4: Commit** `demo: one-click start_demo.bat for other PCs`.

### Task 3: Free-demo fallback help for T1

**Files:**
- Modify: `demo/app.html` (T1 task object ~l.482; `generateHint` ~l.976; `hintHtml` ~l.1803)
- Test: `tests/test_app_fallback.test.mjs` (create; harness `setTimeout` must run its callback: `app.ctx.setTimeout = (f) => { f(); return 0; }`)

**Interfaces:**
- T1 gets `fallback: {1: …, 2: …, 3: …, 4: …}` — exact texts = spec "T1 yedek ipucu taslakları" (L4 = reference fix from `tests/test_tasks.py` FIXES["T1"] in a ```python block + the one-line explanation).
- Hint objects get `source: "canned" | "fallback" | "llm"`.
- `hint_shown` log adds `fallback_reason: "llm_offline" | "llm_error"` and `llm_error` (string) when the fallback replaced a failed request.

- [ ] **Step 1: Write failing tests** — setup: `S.session = { pid: "D", mode: "demo" | "study", plan: [], step: 0 }; S.task = taskById("T1"); S.cond = "C"; resetTaskState(); S.active = true;`
  - `demo + LLM offline → T1 fallback text, model "fallback"`: `S.llmOk = false; await generateHint(1)` → last hint `.text === T1.fallback[1]`, `.status === "done"`, `.source === "fallback"`; last `hint_shown` has `model: "fallback", fallback_reason: "llm_offline"`.
  - `fallback when the LLM request fails`: `S.llmOk = true; fetch` rejects (harness default) → hint text = `fallback[2]` for `generateHint(2)`, `error` null, `fallback_reason: "llm_error"`, `llm_error` non-empty.
  - `study + LLM offline → still hint_unavailable`: no hint pushed, last log `ev === "hint_unavailable"`.
  - `every fallback level 1–4 is non-empty and L4 contains max(best, current)`.
  - `hint card labels fallback help`: `hintHtml({ ...fallback hint, status: "done" })` contains `pre-written (LLM offline)`.
- [ ] **Step 2: Run** `node --test tests/test_app_fallback.test.mjs` → FAIL.
- [ ] **Step 3: Implement** — add `fallback` to T1; in `generateHint` choose `pre = S.task.canned` (source canned) or, when `!isStudy() && S.task.fallback && !S.llmOk`, the fallback; skip the unavailable-notice when `pre` exists; extract `streamText(h, text)` (the existing 6-char/20 ms loop) for both; after an LLM error, if `!isStudy() && S.task.fallback`, keep the error text in `llmError`, clear `h.error`/`h.text`, stream the fallback; log `model` = `"canned" | "fallback" | settings.model`. In `hintHtml` meta: `h.source === "fallback"` → `pre-written (LLM offline)`.
- [ ] **Step 4: Run** `node --test tests/*.test.mjs` and `python -m pytest tests -q` → all pass.
- [ ] **Step 5: Commit** `app: pre-written T1 help in Free demo when the LLM is offline`.

### Task 4: Live check with the device

- [ ] Device plugged in, Serial Monitor closed, Ollama **stopped**. Run `demo/start_demo.bat`.
- [ ] Bridge window shows the auto-chosen COM; app header shows the device; Free demo → C → T1: dial, Run (fail) → offer (LED + vibration), Request ×4 → L1–L4 pre-written cards.
- [ ] Unplug → bridge prints waiting; plug into another USB socket → reconnects; a button press reaches the app.
