"""USB-serial transport for the study device (fallback when Wi-Fi is not available).

The ESP32 firmware (firmware/calibrated_device) can switch its transport live:
    {"cmd":"config","transport":"serial"}   from the app, or
    transport serial                         in the Arduino Serial Monitor.
In serial mode it writes one JSON event per line on USB and reads JSON commands
from USB. This bridge connects that port to the WebSocket relay, so the app does
not notice which transport is in use.

    pip install pyserial websockets
    python demo/server.py                     # terminal 1
    python demo/serial_bridge.py              # terminal 2: finds the ESP32 port by its USB id
    python demo/serial_bridge.py COM11        # or name the port (Linux/macOS: /dev/ttyUSB0)
    demo/start_demo.bat                       # Windows: both of the above + the browser, one double-click

The bridge does not exit when something goes away: it waits for server.py and,
when the cable is pulled, for the ESP32 to come back (on any USB socket).
Close the Arduino Serial Monitor first: only one program can open the port.
Lines starting with '#' are human-readable firmware logs and are only printed.
"""

from __future__ import annotations  # `str | None` annotations on Python 3.9

import asyncio
import json
import sys
import time

import serial  # pyserial
from serial.tools import list_ports
from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException

# ESP32 boot noise can contain bytes the Windows console code page (e.g. cp1254) cannot print;
# print a placeholder instead of crashing the bridge.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

DEFAULT_RELAY = "ws://localhost:8765"
RETRY_S = 2.0
# USB-UART chips found on ESP32 boards, most likely first. pid None = any product of that vendor.
ESP32_USB_IDS = [
    (0x10C4, 0xEA60),  # Silicon Labs CP210x (our boxed ESP32 DevKit)
    (0x1A86, 0x7523),  # WCH CH340
    (0x1A86, 0x55D4),  # WCH CH9102
    (0x303A, None),    # Espressif native USB (ESP32-S2/S3/C3)
]


def parse_args(argv: list[str]) -> tuple[str | None, str]:
    """[port] [relay] -> (port or None for auto-detect, relay URL)."""
    port = argv[0] if len(argv) > 0 else None
    relay = argv[1] if len(argv) > 1 else DEFAULT_RELAY
    return port, relay


def esp32_candidates(ports) -> list[str]:
    """Device names of the ports that look like an ESP32, best match first."""
    found = []
    for vid, pid in ESP32_USB_IDS:
        for p in ports:
            if p.vid == vid and (pid is None or p.pid == pid) and p.device not in found:
                found.append(p.device)
    return found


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


async def bridge(ser, ws) -> None:
    """Relay both directions until one side fails, then stop the other.

    Raises the serial error when the ESP32 goes away, the relay error when the relay
    connection breaks, and ConnectionError when the relay closes normally.
    """
    to_ws = asyncio.create_task(serial_to_ws(ser, ws))
    to_dev = asyncio.create_task(ws_to_serial(ser, ws))
    _, pending = await asyncio.wait({to_ws, to_dev}, return_when=asyncio.FIRST_COMPLETED)
    for t in pending:
        t.cancel()
    await asyncio.gather(*pending, return_exceptions=True)
    for t in (to_ws, to_dev):
        if t.done() and not t.cancelled() and t.exception():
            raise t.exception()
    raise ConnectionError("relay connection closed")


async def wait_for_port() -> str:
    announced = False
    while True:
        ports = list_ports.comports()
        found = esp32_candidates(ports)
        if found:
            if len(found) > 1:
                print(f"Several ESP32-like ports ({', '.join(found)}); using {found[0]}. Name a port to choose another.")
            return found[0]
        if not announced:
            seen = ", ".join(p.device for p in ports) or "none"
            print(f"Waiting for the ESP32 on USB (ports now: {seen}). Use a data cable, not a charge-only one.")
            announced = True
        await asyncio.sleep(RETRY_S)


def open_serial(port: str):
    """Open the port and put the device into serial transport (blocking)."""
    global device_on_ws
    ser = serial.Serial(port, 115200, timeout=0.5)
    time.sleep(0.8)
    ser.write(b"transport serial\n")
    time.sleep(0.2)
    ser.write(b"set dial 1\n")
    device_on_ws = False
    return ser


async def main(argv: list[str]) -> None:
    port_arg, relay = parse_args(argv)
    while True:
        try:
            async with connect(relay) as ws:
                print(f"Relay connected: {relay}")
                while True:
                    port = port_arg or await wait_for_port()
                    try:
                        ser = await asyncio.to_thread(open_serial, port)
                    except serial.SerialException as e:
                        print(f"Cannot open {port} ({e}). Close the Arduino Serial Monitor or any other bridge. Retrying...")
                        await asyncio.sleep(RETRY_S)
                        continue
                    print(f"Bridging {port} <-> {relay}. Ctrl+C to stop.")
                    try:
                        await bridge(ser, ws)
                    except serial.SerialException as e:
                        print(f"ESP32 on {port} disconnected ({e}). Plug it in again, any USB socket works.")
                    finally:
                        ser.close()
        except (OSError, asyncio.TimeoutError, WebSocketException) as e:
            print(f"Relay {relay} not reachable ({e}). Is server.py running? Retrying...")
            await asyncio.sleep(RETRY_S)


if __name__ == "__main__":
    try:
        asyncio.run(main(sys.argv[1:]))
    except KeyboardInterrupt:
        pass
