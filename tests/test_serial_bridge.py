"""demo/serial_bridge.py: finding the ESP32 port by USB id, argument parsing, and how bridge() ends.

    python -m pytest tests/test_serial_bridge.py -q
"""

import asyncio
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest
import serial

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("serial_bridge", ROOT / "demo" / "serial_bridge.py")
sb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sb)


def port(device, vid=None, pid=None):
    return SimpleNamespace(device=device, vid=vid, pid=pid)


def test_prefers_cp210x_then_ch340_then_espressif():
    ports = [
        port("COM3", 0x1A86, 0x7523),   # CH340
        port("COM4"),                   # Bluetooth serial: no USB ids
        port("COM11", 0x10C4, 0xEA60),  # CP210x (our boxed ESP32)
        port("COM9", 0x303A, 0x1001),   # ESP32-S3 native USB
    ]
    assert sb.esp32_candidates(ports) == ["COM11", "COM3", "COM9"]


def test_no_usb_ids_means_no_candidates():
    assert sb.esp32_candidates([port("COM1"), port("COM4"), port("COM6", 0x8087, 0x0AAA)]) == []


def test_parse_args():
    assert sb.parse_args([]) == (None, "ws://localhost:8765")
    assert sb.parse_args(["COM7"]) == ("COM7", "ws://localhost:8765")
    assert sb.parse_args(["COM7", "ws://10.0.0.2:8765"]) == ("COM7", "ws://10.0.0.2:8765")


class FakeSerial:
    def __init__(self, readline):
        self._readline = readline
        self.written = []

    def readline(self):
        return self._readline()

    def write(self, data):
        self.written.append(data)


class BlockingWs:
    """A relay connection that stays open and never sends anything."""

    def __init__(self):
        self.cancelled = False
        self.sent = []

    async def send(self, msg):
        self.sent.append(msg)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            self.cancelled = True
            raise


class ClosedWs:
    """A relay connection that has already closed: iteration ends at once."""

    async def send(self, msg):
        pass

    def __aiter__(self):
        return self

    async def __anext__(self):
        raise StopAsyncIteration


def test_bridge_raises_serial_error_and_cancels_ws_side():
    def unplugged():
        raise serial.SerialException("ClearCommError failed (device unplugged)")

    ws = BlockingWs()
    with pytest.raises(serial.SerialException):
        asyncio.run(asyncio.wait_for(sb.bridge(FakeSerial(unplugged), ws), 5))
    assert ws.cancelled


def test_bridge_raises_connection_error_when_relay_closes():
    with pytest.raises(ConnectionError):
        asyncio.run(asyncio.wait_for(sb.bridge(FakeSerial(lambda: b""), ClosedWs()), 5))
