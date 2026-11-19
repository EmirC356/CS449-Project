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

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM5"
RELAY = sys.argv[2] if len(sys.argv) > 2 else "ws://localhost:8765"


async def serial_to_ws(ser, ws):
    while True:
        raw = await asyncio.to_thread(ser.readline)
        line = raw.decode("utf-8", "replace").strip()
        if not line:
            continue
        if line.startswith("{"):
            await ws.send(line)
            print("device ->", line)
        else:
            print(line)


async def ws_to_serial(ser, ws):
    async for message in ws:
        try:
            data = json.loads(message)
        except json.JSONDecodeError:
            continue
        if data.get("cmd"):  # only commands go to the device
            ser.write((json.dumps(data, separators=(",", ":")) + "\n").encode())
            print("-> device", message)


async def main():
    ser = serial.Serial(PORT, 115200, timeout=0.5)
    async with connect(RELAY) as ws:
        print(f"Bridging {PORT} <-> {RELAY}. Ctrl+C to stop.")
        await asyncio.gather(serial_to_ws(ser, ws), ws_to_serial(ser, ws))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
