# Firmware host test (no board needed)

Compiles the **real** `firmware/calibrated_device/calibrated_device.ino` on a PC against small stand-ins for the ESP32 core, `WiFi.h` and the WebSockets library (`stubs/`), then drives it through the protocol the app relies on:

```
python firmware/host_test/run_host_test.py
```

Needs Python 3 and a C++ compiler: g++, clang++, or Visual Studio with "Desktop development with C++" (found automatically).

**Scenarios** (`host_main.cpp`): boot, Wi-Fi connect (hello + dial), Request, offer L3 (3 pulses), Request clears the offer, Defer (dim green) and an offer refused while deferred, the defer timer ending on the device, Silence on/off and an offer refused while silenced, live config from the app, from the serial console and from the DEFER+SILENCE hold, sync, blink, ping/ack, an unknown command, switching to USB serial and back, the dial, disconnect.

**Checks** (`run_host_test.py`): every device message is valid JSON with `"source":"esp32"` and an increasing `seq`; the expected event, LED colour and number of vibration pulses per scenario; messages go over the right transport during a switch; `demo/app.html` handles every event the device sends. Breaking the firmware on purpose (for example letting offers through while deferred) makes it fail.

**What it does not replace:**
- A real build in the Arduino IDE (Board: ESP32 Dev Module, esp32 core by Espressif, library "WebSockets" by Markus Sattler). The stubs imitate the core; they are not the core.
- The V1–V5 measurements on the wired board (latency, debounce, tactons, state consistency, failover): real timing, real Wi-Fi.

**Open question for P1 (found 21 Nov, not changed):** the first dial reading happens before Wi-Fi is up and is dropped, so the app only gets a `confidence` event once the dial is *moved* (the test asserts this current behaviour). Re-sending the dial position after every (re)connect looks like the obvious fix, but it is not safe as it is: the app treats every `confidence` event as participant input. At start-up the value would be wiped by the next task start anyway; on a mid-session reconnect it would overwrite the participant's rating (which feeds the offer policy), or answer the pre-task question for them. If the dial should report its resting position, the app needs a separate "dial position on connect" event that it does not log as an answer. Decide this together with P2/P3.

The only compiler warning (C4267, `size_t` → `unsigned int` in `m.reserve(length)`) does not matter on the ESP32, where both are 32-bit.
