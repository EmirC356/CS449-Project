"""Simulated ESP32 for testing without hardware (backup mode only).

Speaks the same protocol as firmware/calibrated_device (v2): the device owns the
Silence / Defer state, refuses offers while deferred or silenced, encodes the
offered level as vibration pulses, acknowledges every command with an id, and
accepts live config changes.

    python demo/fake_esp32.py                 # relay on this laptop
    python demo/fake_esp32.py 192.168.1.10    # relay on another machine
    python demo/fake_esp32.py localhost:8799  # relay on another port

Keys (then Enter):
    (empty) = request   d = defer   s = silence   1-5 = confidence dial
    p = DEFER+SILENCE hold (next haptic pattern)   get = show config   q = quit
"""

import asyncio
import json
import sys
import time

from websockets.asyncio.client import connect

HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"
# "host:port" is used as given (e2e_smoke.py passes localhost:8799); a bare host gets the default port 8765
URL = f"ws://{HOST}" if ":" in HOST else f"ws://{HOST}:8765"
PATTERNS = ["off", "single", "pulses", "burst"]

cfg = {"vib_ms": 440, "vib_strength": 255, "pattern": "burst", "defer_s": 120,
       "brightness": 255, "dial": 1, "transport": "ws"}
state = {"silenced": False, "defer_until": 0.0, "offer": False, "seq": 0}
t0 = time.monotonic()


def deferred() -> bool:
    return time.monotonic() < state["defer_until"]


async def send(ws, event, **extra):
    state["seq"] += 1
    msg = {"source": "esp32", "event": event, "seq": state["seq"],
           "ms": int((time.monotonic() - t0) * 1000), **extra}
    await ws.send(json.dumps(msg))
    return msg


def vibrate(level):
    if cfg["pattern"] == "off":
        return
    if cfg["pattern"] == "burst":
        print(f"  [VIBRATE] 4 fast pulses x {max(180, cfg['vib_ms'] // 2)} ms")
    elif cfg["pattern"] == "single" or level < 1:
        print(f"  [VIBRATE] {cfg['vib_ms']} ms")
    else:
        print(f"  [VIBRATE] {min(level, 4)} pulses x {max(120, cfg['vib_ms'] // 2)} ms")


def apply_config(data):
    for key in ("vib_ms", "vib_strength", "defer_s", "brightness", "dial"):
        if key in data:
            cfg[key] = int(data[key])
    if data.get("pattern") in PATTERNS:
        cfg["pattern"] = data["pattern"]
    if data.get("transport") in ("ws", "serial"):
        cfg["transport"] = data["transport"]
        if cfg["transport"] == "serial":
            print("  (simulator stays on WebSocket; the real board would switch to USB serial)")


async def listen(ws):
    async for message in ws:
        try:
            data = json.loads(message)
        except json.JSONDecodeError:
            continue
        cmd = data.get("cmd")
        if not cmd:
            continue
        if cmd == "offer":
            level = int(data.get("level", 1))
            if state["silenced"] or deferred():
                reason = "silenced" if state["silenced"] else "deferred"
                await send(ws, "offer_blocked", level=level, reason=reason)
                print(f"  [OFFER L{level} REFUSED by device: {reason}]")
            else:
                state["offer"] = True
                print(f"  [LED] yellow breathing (offer L{level})")
                vibrate(level)
        elif cmd == "blink":
            print(f"  [LED] flash {data.get('led', 'white')}")
            if data.get("vibrate"):
                print(f"  [VIBRATE] {data['vibrate']} ms")
        elif cmd == "led_off":
            state["offer"] = False
            print("  [LED] offer cleared")
        elif cmd == "led_on":
            if data.get("led") == "blue":
                state["silenced"] = True
            print("  [LED] blue (silenced)")
        elif cmd == "sync":
            state["silenced"] = bool(data.get("silenced", False))
            secs = int(data.get("defer_s", 0))
            state["defer_until"] = time.monotonic() + secs if secs > 0 else 0.0
            state["offer"] = False
            print(f"  [SYNC] silenced={state['silenced']} defer_s={secs}")
        elif cmd == "config":
            apply_config(data)
            await send(ws, "config", cfg=cfg, by="app")
            print(f"  [CONFIG from app] {cfg}")
            vibrate(2)
        if "id" in data:
            await send(ws, "ack", id=data["id"], cmd=cmd)


async def watch_defer(ws):
    while True:
        await asyncio.sleep(0.2)
        if state["defer_until"] and not deferred():
            state["defer_until"] = 0.0
            await send(ws, "state", defer="ended")
            print("  [DEFER ended on device]")


async def main():
    async with connect(URL) as ws:
        print(f"Fake ESP32 (protocol v2) connected to {URL}", flush=True)
        print("Enter = request | d = defer | s = silence | 1-5 = dial | p = pattern hold | get | q")
        left = max(0, int(state["defer_until"] - time.monotonic() + 0.999)) if deferred() else 0
        await send(ws, "hello", fw="2.0-sim", cfg=cfg, silenced=state["silenced"], defer_left_s=left)
        tasks = [asyncio.create_task(listen(ws)), asyncio.create_task(watch_defer(ws))]
        while True:
            key = (await asyncio.to_thread(input)).strip().lower()
            if key == "q":
                break
            if key == "get":
                print(f"  cfg={cfg} silenced={state['silenced']} deferred={deferred()}")
            elif key in ("1", "2", "3", "4", "5"):
                await send(ws, "confidence", value=int(key))
                print(f"-> confidence {key}")
            elif key == "d":
                state["offer"] = False
                if deferred():
                    state["defer_until"] = 0.0
                    await send(ws, "defer", defer_s=0)
                    print("-> defer cancelled")
                else:
                    state["defer_until"] = time.monotonic() + cfg["defer_s"]
                    await send(ws, "defer", defer_s=cfg["defer_s"])
                    print(f"-> defer ({cfg['defer_s']} s, timer runs on the device)")
            elif key == "s":
                state["silenced"] = not state["silenced"]
                state["offer"] = False
                await send(ws, "silence", silenced=state["silenced"])
                print(f"-> silence, now {'ON' if state['silenced'] else 'off'}")
            elif key == "p":
                cfg["pattern"] = PATTERNS[(PATTERNS.index(cfg["pattern"]) + 1) % 3]
                await send(ws, "config", cfg=cfg, by="device")
                print(f"-> haptic pattern changed on the device: {cfg['pattern']}")
            else:
                state["offer"] = False
                await send(ws, "request")
                print("-> request")
        for t in tasks:
            t.cancel()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, ConnectionRefusedError, OSError) as e:
        if not isinstance(e, KeyboardInterrupt):
            print(f"Could not reach the relay at {URL}. Is 'python demo/server.py' running?")
