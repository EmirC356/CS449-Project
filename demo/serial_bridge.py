"""USB-serial transport for the study device (fallback when Wi-Fi is not available).

The ESP32 firmware (firmware/calibrated_device) can switch its transport live:
    {"cmd":"config","transport":"serial"}   from the app, or
    transport serial                         in the Arduino Serial Monitor.
In serial mode it writes one JSON event per line on USB and reads JSON commands
from USB. This bridge connects that port to the WebSocket relay, so the app does
not notice which transport is in use.

    pip install pyserial websockets
    python demo/server.py                     # terminal 1
    python demo/serial_bridge.py COM5         # terminal 2 (Linux/macOS: /dev/ttyUSB0)

Close the Arduino Serial Monitor first: only one program can open the port.
Lines starting with '#' are human-readable firmware logs and are only printed.
"""

import asyncio
import json
import sys

import serial  # pyserial
from websockets.asyncio.client import connect

# ESP32 boot noise can contain bytes the Windows console code page (e.g. cp1254) cannot print;
# print a placeholder instead of crashing the bridge.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM5"
RELAY = sys.argv[2] if len(sys.argv) > 2 else "ws://localhost:8765"


def extract_json_event(line: str) -> str | None:
    if not line or line.startswith("#"):
        return None
    cand = None
    if "{" in line and "}" in line:
        cand = line[line.index("{"):line.rindex("}") + 1]
    elif '"event":' in line and "}" in line:
        # Recover from occasional Windows CP210x USB-UART leading-byte truncation (e.g. missing '{"so')
        cand = '{"source":"esp32",' + line[line.index('"event":'):line.rindex("}") + 1]
    if not cand:
        return None
    try:
        obj = json.loads(cand)
        if isinstance(obj, dict):
            return json.dumps(obj, separators=(",", ":"))
    except json.JSONDecodeError:
        return None
    return None


device_on_ws = False


async def serial_to_ws(ser, ws):
    global device_on_ws
    while True:
        raw = await asyncio.to_thread(ser.readline)
        line = raw.decode("utf-8", "replace").strip()
        if not line:
            continue
        if line.startswith("# transport = ws"):
            device_on_ws = True
        elif line.startswith("# transport = serial"):
            device_on_ws = False
        recovered = extract_json_event(line)
        if recovered:
            await ws.send(recovered)
            print("device ->", recovered)
        else:
            print(line)


async def ws_to_serial(ser, ws):
    async for message in ws:
        try:
            data = json.loads(message)
        except json.JSONDecodeError:
            continue
        if not data.get("cmd") or data.get("source") == "esp32":
            continue  # only app commands go to the device; never echo esp32 acks
        if device_on_ws and not (data.get("cmd") == "config" and data.get("transport") == "serial"):
            continue  # while device is on Wi-Fi WS, let Wi-Fi deliver commands without duplicating over USB
        ser.write((json.dumps(data, separators=(",", ":")) + "\n").encode())
        print("-> device", message)


async def main():
    ser = serial.Serial(PORT, 115200, timeout=0.5)
    await asyncio.sleep(0.8)
    ser.write(b"transport serial\n")
    await asyncio.sleep(0.2)
    ser.write(b"set dial 1\n")
    async with connect(RELAY) as ws:
        print(f"Bridging {PORT} <-> {RELAY}. Ctrl+C to stop.")
        await asyncio.gather(serial_to_ws(ser, ws), ws_to_serial(ser, ws))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
