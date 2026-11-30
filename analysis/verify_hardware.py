"""Hardware verification suite (V1 latency, V2 button debounce, V4 state consistency).

Connects to the live WebSocket relay (ws://localhost:8765) while server.py and
serial_bridge.py (or Wi-Fi ESP32) are running, and tests the real ESP32 board.

Usage:
    python analysis/verify_hardware.py --v1 --v4
    python analysis/verify_hardware.py --v2 --button request --count 50
"""

import argparse
import asyncio
import json
import statistics
import time

from websockets.asyncio.client import connect

RELAY = "ws://localhost:8765"


def percentile(xs, p):
    if not xs:
        return None
    s = sorted(xs)
    idx = min(len(s) - 1, int(p * len(s)))
    return s[idx]


async def run_v1(ws, n=100, interval=0.06):
    print(f"\n=== V1: Latency Test ({n} pings) ===")
    rtts = []
    sent_times = {}
    base_id = 10000

    async def reader():
        async for raw in ws:
            try:
                m = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if m.get("source") == "esp32" and m.get("event") == "ack":
                cid = m.get("id")
                if cid in sent_times:
                    rtts.append((time.perf_counter() - sent_times.pop(cid)) * 1000.0)
                    if len(rtts) >= n:
                        return

    rtask = asyncio.create_task(reader())
    for i in range(n):
        cid = base_id + i
        sent_times[cid] = time.perf_counter()
        await ws.send(json.dumps({"source": "app", "id": cid, "cmd": "ping"}))
        await asyncio.sleep(interval)

    try:
        await asyncio.wait_for(rtask, timeout=2.0)
    except asyncio.TimeoutError:
        rtask.cancel()

    res = {
        "sent": n,
        "received": len(rtts),
        "lost": n - len(rtts),
        "min_ms": round(min(rtts), 2) if rtts else None,
        "median_ms": round(statistics.median(rtts), 2) if rtts else None,
        "mean_ms": round(statistics.mean(rtts), 2) if rtts else None,
        "p95_ms": round(percentile(rtts, 0.95), 2) if rtts else None,
        "max_ms": round(max(rtts), 2) if rtts else None,
        "pass": len(rtts) == n and (percentile(rtts, 0.95) or 9999) < 200.0,
    }
    print(json.dumps(res, indent=2))
    return res


async def run_v4(ws):
    print("\n=== V4: Real-Hardware State & AI-Filter Consistency ===")
    events = []
    cid_counter = [20000]

    async def reader():
        async for raw in ws:
            try:
                m = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if m.get("source") == "esp32":
                events.append((time.perf_counter(), m))

    rtask = asyncio.create_task(reader())

    async def send_cmd(cmd, **extra):
        cid_counter[0] += 1
        cid = cid_counter[0]
        start_len = len(events)
        await ws.send(json.dumps({"source": "app", "id": cid, "cmd": cmd, **extra}))
        t0 = time.perf_counter()
        while time.perf_counter() - t0 < 2.0:
            for _, ev in events[start_len:]:
                if ev.get("event") == "ack" and ev.get("id") == cid:
                    await asyncio.sleep(0.1)
                    return events[start_len:]
            await asyncio.sleep(0.02)
        return events[start_len:]

    checks = []

    def check(name, ok, detail=""):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" ({detail})" if detail else ""))

    # 1. Reset state cleanly
    evs = await send_cmd("sync", silenced=False, defer_s=0)
    check("1. Reset to idle (sync)", any(e.get("event") == "ack" for _, e in evs))

    # 2. Offer while idle -> accepted (no offer_blocked)
    evs = await send_cmd("offer", level=1)
    check("2. Offer accepted when idle", not any(e.get("event") == "offer_blocked" for _, e in evs))
    await asyncio.sleep(0.4)
    await send_cmd("led_off")

    # 3. Silence ON -> offer MUST be refused by ESP32
    await send_cmd("sync", silenced=True, defer_s=0)
    evs = await send_cmd("offer", level=2)
    blk = [e for _, e in evs if e.get("event") == "offer_blocked"]
    check("3. Offer refused while silenced", len(blk) == 1 and blk[0].get("reason") == "silenced", str(blk))

    # 4. Defer 5s ON -> offer MUST be refused by ESP32 with reason=deferred
    await send_cmd("sync", silenced=False, defer_s=5)
    evs = await send_cmd("offer", level=3)
    blk = [e for _, e in evs if e.get("event") == "offer_blocked"]
    check("4. Offer refused while deferred", len(blk) == 1 and blk[0].get("reason") == "deferred", str(blk))

    # 5. Wait for ESP32 autonomous defer expiry
    print("  ... waiting ~5.5s for ESP32 autonomous defer expiry ...")
    idx_before = len(events)
    t0 = time.perf_counter()
    ended = None
    while time.perf_counter() - t0 < 7.0:
        for _, e in events[idx_before:]:
            if e.get("event") == "state" and e.get("defer") == "ended":
                ended = e
                break
        if ended:
            break
        await asyncio.sleep(0.05)
    check("5. ESP32 autonomously emits state defer=ended", ended is not None, f"elapsed={time.perf_counter()-t0:.2f}s")

    # 6. Offer after defer expires -> accepted
    evs = await send_cmd("offer", level=1)
    check("6. Offer accepted after defer expired", not any(e.get("event") == "offer_blocked" for _, e in evs))
    await asyncio.sleep(0.4)
    await send_cmd("led_off")

    # 7. Live config change & restore
    evs = await send_cmd("config", defer_s=10)
    cfgs = [e for _, e in evs if e.get("event") == "config" and e.get("cfg", {}).get("defer_s") == 10]
    check("7. Live config change defer_s=10 confirmed", len(cfgs) >= 1)
    await asyncio.sleep(0.4)
    evs = await send_cmd("config", defer_s=120)
    cfgs2 = [e for _, e in evs if e.get("event") == "config" and e.get("cfg", {}).get("defer_s") == 120]
    check("8. Live config restore defer_s=120 confirmed", len(cfgs2) >= 1)

    # Final clean idle
    await send_cmd("sync", silenced=False, defer_s=0)

    # Check sequence continuity across all captured events
    seqs = [e["seq"] for _, e in events if "seq" in e]
    gaps = [(seqs[i], seqs[i + 1]) for i in range(len(seqs) - 1) if seqs[i + 1] != seqs[i] + 1]
    check("9. Continuous seq numbers (0 dropped events)", len(gaps) == 0, f"events={len(seqs)}, gaps={gaps}")

    rtask.cancel()
    passed = sum(1 for c in checks if c["pass"])
    print(f"V4 summary: {passed}/{len(checks)} passed")
    return {"passed": passed, "total": len(checks), "checks": checks}


async def run_v2(ws, button, target_count, timeout_s=90):
    print(f"\n=== V2: Debounce Test — press {button.upper()} {target_count} times ===")
    hits = []
    seqs = []
    t_start = time.perf_counter()
    try:
        while len(hits) < target_count:
            raw = await asyncio.wait_for(ws.recv(), timeout=timeout_s)
            try:
                m = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if m.get("source") != "esp32":
                continue
            if "seq" in m:
                seqs.append(m["seq"])
            if m.get("event") == button:
                hits.append(m.get("ms", int(time.perf_counter() * 1000)))
                print(f"  [{len(hits):02d}/{target_count}] {button} seq={m.get('seq')} ms={m.get('ms')}")
    except asyncio.TimeoutError:
        print(f"  Timed out with {len(hits)}/{target_count} presses.")

    deltas = [hits[i + 1] - hits[i] for i in range(len(hits) - 1)]
    doubles = [d for d in deltas if d < 100]
    gaps = [(seqs[i], seqs[i + 1]) for i in range(len(seqs) - 1) if seqs[i + 1] != seqs[i] + 1]
    res = {
        "button": button,
        "count": len(hits),
        "target": target_count,
        "min_delta_ms": min(deltas) if deltas else None,
        "doubles_under_100ms": len(doubles),
        "seq_gaps": gaps,
        "elapsed_s": round(time.perf_counter() - t_start, 2),
        "pass": len(hits) == target_count and len(doubles) == 0 and len(gaps) == 0,
    }
    print(json.dumps(res, indent=2))
    return res


async def run_v5(ws):
    print("\n=== V5: Live Transport Failover (USB serial -> Wi-Fi WS -> USB serial) ===")
    events = []
    cid_counter = [30000]

    async def reader():
        async for raw in ws:
            try:
                m = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if m.get("source") == "esp32":
                events.append((time.perf_counter(), m))

    rtask = asyncio.create_task(reader())

    async def wait_event(pred, start_idx, timeout=15.0):
        t0 = time.perf_counter()
        while time.perf_counter() - t0 < timeout:
            for ts, e in events[start_idx:]:
                if pred(e):
                    return ts, e
            await asyncio.sleep(0.02)
        return None, None

    async def ping_batch(n, label):
        rtts = []
        for _ in range(n):
            cid_counter[0] += 1
            cid = cid_counter[0]
            idx = len(events)
            t0 = time.perf_counter()
            await ws.send(json.dumps({"source": "app", "id": cid, "cmd": "ping"}))
            ts, ev = await wait_event(lambda e: e.get("event") == "ack" and e.get("id") == cid, idx, timeout=2.0)
            if ev:
                rtts.append((ts - t0) * 1000.0)
            await asyncio.sleep(0.05)
        summary = {
            "label": label,
            "sent": n,
            "received": len(rtts),
            "median_ms": round(statistics.median(rtts), 2) if rtts else None,
            "p95_ms": round(percentile(rtts, 0.95), 2) if rtts else None,
            "max_ms": round(max(rtts), 2) if rtts else None,
        }
        print(f"  [{label}] {summary}")
        return summary

    # Step 1: verify serial works
    s1 = await ping_batch(10, "serial_before")

    # Step 2: switch serial -> Wi-Fi WS
    idx = len(events)
    t_switch = time.perf_counter()
    cid_counter[0] += 1
    await ws.send(json.dumps({"source": "app", "id": cid_counter[0], "cmd": "config", "transport": "ws"}))
    ts_ws, hello_ws = await wait_event(
        lambda e: e.get("event") == "hello" and e.get("cfg", {}).get("transport") == "ws",
        idx, timeout=20.0,
    )
    ws_join_s = round(ts_ws - t_switch, 2) if ts_ws else None
    print(f"  [switch serial -> ws] connected={hello_ws is not None} elapsed={ws_join_s}s seq={hello_ws.get('seq') if hello_ws else None}")

    s_ws = None
    if hello_ws:
        s_ws = await ping_batch(50, "wifi_ws")

    # Step 3: switch Wi-Fi WS -> serial
    idx = len(events)
    t_back = time.perf_counter()
    cid_counter[0] += 1
    await ws.send(json.dumps({"source": "app", "id": cid_counter[0], "cmd": "config", "transport": "serial"}))
    ts_ser, hello_ser = await wait_event(
        lambda e: e.get("event") == "hello" and e.get("cfg", {}).get("transport") == "serial",
        idx, timeout=10.0,
    )
    ser_join_s = round(ts_ser - t_back, 2) if ts_ser else None
    print(f"  [switch ws -> serial] connected={hello_ser is not None} elapsed={ser_join_s}s seq={hello_ser.get('seq') if hello_ser else None}")

    s2 = await ping_batch(10, "serial_after")

    seqs = [e["seq"] for _, e in events if "seq" in e]
    gaps = [(seqs[i], seqs[i + 1]) for i in range(len(seqs) - 1) if seqs[i + 1] != seqs[i] + 1]
    res = {
        "serial_before": s1,
        "ws_join_s": ws_join_s,
        "wifi_ws": s_ws,
        "serial_return_s": ser_join_s,
        "serial_after": s2,
        "total_events": len(seqs),
        "seq_range": [seqs[0], seqs[-1]] if seqs else None,
        "seq_gaps": gaps,
        "pass": bool(hello_ws and hello_ser and s_ws and s_ws["received"] == 50 and s2["received"] == 10 and len(gaps) == 0),
    }
    print(json.dumps(res, indent=2))
    rtask.cancel()
    return res


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--relay", default=RELAY)
    ap.add_argument("--v1", action="store_true")
    ap.add_argument("--pings", type=int, default=100)
    ap.add_argument("--v4", action="store_true")
    ap.add_argument("--v5", action="store_true")
    ap.add_argument("--v2", action="store_true")
    ap.add_argument("--button", choices=["request", "defer", "silence"], default="request")
    ap.add_argument("--count", type=int, default=50)
    args = ap.parse_args()

    async with connect(args.relay) as ws:
        if args.v1:
            await run_v1(ws, n=args.pings)
        if args.v4:
            await run_v4(ws)
        if args.v5:
            await run_v5(ws)
        if args.v2:
            await run_v2(ws, args.button, args.count)


if __name__ == "__main__":
    asyncio.run(main())
