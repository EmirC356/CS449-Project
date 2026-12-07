# Firmware host test (no board needed)

Compiles the **real** `firmware/calibrated_device/calibrated_device.ino` on a PC against small stand-ins for the ESP32 core, `WiFi.h`, the SoC register headers (`soc/`) and the WebSockets library (`stubs/`), then drives it through the protocol the app relies on:

```
python firmware/host_test/run_host_test.py
```

Needs Python 3 and a C++ compiler: g++, clang++, or Visual Studio with "Desktop development with C++" (found automatically).

**Firmware defaults the test assumes** (from the sketch, verified on the board): USB serial transport at boot (hello goes out at once over serial), buttons active-HIGH (to 3V3, `INPUT_PULLDOWN`, `btn_high: 1`), haptic pattern `burst` (4 long pulses whatever the level) with `vib_ms` 600, common-anode RGB LED, and the dial read inverted (turning clockwise lowers the ADC value and raises confidence). The harness presses buttons with the polarity in `cfg.btnHigh` and reports the LED as the logical colour (it undoes `COMMON_ANODE`), so the expected colours stay readable.

**Scenarios** (`host_main.cpp`): boot over serial (hello + resting dial), switch to Wi-Fi from the console (a dial move while it connects is dropped) and connect (hello), Request, an offer in the default burst pattern (4 pulses), Request clears the offer, Defer (dim green) and an offer refused while deferred, the defer timer ending on the device, Silence on/off and an offer refused while silenced, live config from the app, from the serial console and from the DEFER+SILENCE hold (single -> pulses -> burst), Defer as a toggle (a second press cancels it, `defer_s: 0`), the `pins` console command, switching the buttons to active-LOW and back (`btn_high`), sync, an L3 offer in the `pulses` pattern (3 pulses, the level tacton), blink, ping/ack, an unknown command, switching to USB serial and back (no vibration on a transport switch), the dial, disconnect.

**Checks** (`run_host_test.py`): every device message is valid JSON with `"source":"esp32"` and an increasing `seq`; the expected event, LED colour, number of vibration pulses and button pin mode per scenario; messages go over the right transport during a switch; `demo/app.html` handles every event the device sends. A crash of the test program is reported as such (not as missing steps). Breaking the firmware on purpose (for example letting offers through while deferred) makes it fail.

**What it does not replace:**
- A real build in the Arduino IDE (Board: ESP32 Dev Module, esp32 core by Espressif, library "WebSockets" by Markus Sattler). The stubs imitate the core; they are not the core (pin pull-ups/pull-downs, for example, are only recorded, so the `pins` report is not meaningful here).
- The V1–V5 measurements on the wired board (latency, debounce, tactons, state consistency, failover): real timing, real Wi-Fi.

**Open question for P1 (found 21 Nov, updated 1 Dec, not changed):** whether the dial's resting position is sent depends on the transport. Over Wi-Fi the first reading happens before the link is up and is dropped, so the app only gets a `confidence` event once the dial is *moved*. In serial mode (now the default) the link is up at boot, so the resting position goes out as an ordinary `confidence` event about 0.6 s after power-on (the test asserts both current behaviours). The app treats every `confidence` event as participant input: if the pre-task question is open when the device (re)starts (opening the serial port can reset an ESP32), the resting position answers it for the participant; mid-task it overwrites their rating (which feeds the offer policy). If the dial should report its resting position, the app needs a separate "dial position on connect" event that it does not log as an answer. Decide this together with P2/P3.

**Proposed fix (8 Dec, P3, app side, firmware unchanged):** a dial reading that arrives within 1.5 s of `hello` is the resting position: the app logs it as `device_dial_on_connect` and does not use it as an answer (`setConfidenceFromDevice` in `demo/app.html`, tests in `tests/test_app_dial.test.mjs` and `demo/e2e_smoke.py`). Needs P1/P2's OK.

The only compiler warning (C4267, `size_t` → `unsigned int` in `m.reserve(length)`) does not matter on the ESP32, where both are 32-bit.
