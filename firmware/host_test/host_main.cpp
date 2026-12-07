// Host test for firmware/calibrated_device: compiles the REAL sketch against stub headers
// (stubs/) and drives it through the protocol scenarios the app relies on.
// Built and checked by run_host_test.py; do not run this alone.
//
// How it works: there is no board, so this file plays the hardware. It owns a fake clock and
// fake pins, calls the sketch's setup()/loop() itself, and prints what the device did:
//   "## <step>"   start of a scenario step
//   "WS> {...}"   a message the device sent over Wi-Fi (lines starting with "{" went over serial)
//   "VIB n"       how many vibration pulses started during the step
//   "LED r g b"   the LED colour at the end of the step
//   "MODES a b c" the pinMode of the three buttons
// run_host_test.py reads these lines and checks them.
#include "Arduino.h"
#include "WiFi.h"
#include "WebSocketsClient.h"

// The fake hardware. The stubs (stubs/Arduino.h) declare these as extern and read/write them.
unsigned long g_now = 0;   // fake clock: millis() returns this
int g_pin[64];             // what digitalRead()/analogRead() return for each pin
int g_pwm[64];             // last analogWrite() value per pin (motor and LED)
int g_mode[64];            // last pinMode() per pin
SerialStub Serial;
WiFiStub WiFi;

// The sketch itself, included as source. The Arduino IDE adds function prototypes before
// compiling a sketch; run_host_test.py generates the same list into generated_prototypes.h.
#include "generated_prototypes.h"
#include "../calibrated_device/calibrated_device.ino"

// ---- harness helpers ------------------------------------------------------------------------

// Let `ms` milliseconds pass: run loop() every 5 ms, as the board would, and count every time
// the vibration motor switches on (one switch-on = one pulse the participant feels).
static int vibRises = 0, lastVib = 0;
static void tick(unsigned long ms) {
  unsigned long end = g_now + ms;
  while (g_now < end) {
    g_now += 5;
    loop();
    if (g_pwm[VIBRO] > 0 && lastVib == 0) vibRises++;
    lastVib = g_pwm[VIBRO];
  }
}

// With a common-anode LED (COMMON_ANODE) a pin value of 255 means off: undo that to report the colour a person sees.
static int ledLevel(int pin) { return COMMON_ANODE ? 255 - g_pwm[pin] : g_pwm[pin]; }

// Every scenario step is wrapped in step(...) ... endStep(), which print the lines described above.
static void step(const char* name) { std::printf("## %s\n", name); vibRises = 0; }
static void endStep() { std::printf("VIB %d\nLED %d %d %d\n", vibRises, ledLevel(LED_R), ledLevel(LED_G), ledLevel(LED_B)); }
static void printModes() { std::printf("MODES %d %d %d\n", g_mode[BTN_REQUEST], g_mode[BTN_DEFER], g_mode[BTN_SILENCE]); }

// Buttons follow cfg.btnHigh: active-HIGH (to 3V3, INPUT_PULLDOWN) or active-LOW (to GND, INPUT_PULLUP).
static int btnDown() { return cfg.btnHigh ? HIGH : LOW; }
static int btnUp() { return cfg.btnHigh ? LOW : HIGH; }
static void buttonsIdle(bool activeHigh) { for (int p : {BTN_REQUEST, BTN_DEFER, BTN_SILENCE}) g_pin[p] = activeHigh ? LOW : HIGH; }
static void press(int pin, unsigned long hold) { g_pin[pin] = btnDown(); tick(hold); g_pin[pin] = btnUp(); tick(100); }

// Hold DEFER + SILENCE together for 2.3 s (the sketch's COMBO_MS is 2 s): the device switches
// to the next haptic pattern. Release DEFER, then SILENCE, then wait `settle` ms.
static void comboHold(unsigned long settle) {
  g_pin[BTN_DEFER] = btnDown(); g_pin[BTN_SILENCE] = btnDown(); tick(2300);
  g_pin[BTN_DEFER] = btnUp(); tick(50); g_pin[BTN_SILENCE] = btnUp(); tick(settle);
}

// A JSON command from the app (arrives over the WebSocket) and text typed into the serial console.
static void cmd(const char* json) { ws.fire(WStype_TEXT, json); tick(20); }
static void typeSerial(const char* text) { Serial.in += text; tick(20); }

// ---- the scenarios, in order (each step continues from the state the previous one left) ------
int main() {
  setvbuf(stdout, nullptr, _IONBF, 0);                 // a crash must not swallow the steps already run
  for (int i = 0; i < 64; i++) g_pin[i] = HIGH;
  buttonsIdle(cfg.btnHigh);                            // default wiring: active-HIGH, so idle = LOW
  g_pin[POT] = 2048;                                   // dial in the middle -> confidence 3

  // Boot over USB serial, then switch to Wi-Fi from the serial console and connect.
  step("boot"); setup(); tick(100); endStep();                   // default transport is USB serial: hello at once
  step("serial_idle"); tick(3000); endStep();                    // serial link is up, so the resting dial is sent
  step("wifi_start"); typeSerial("transport ws\n"); tick(500);
    g_pin[POT] = 1100; tick(2500); endStep();                    // Wi-Fi takes seconds; the dial moves to 4 meanwhile
  step("connect"); ws.fire(WStype_CONNECTED); tick(400); endStep();

  // The core loop: Request, an offer from the app, Defer and Silence. An offer that arrives while
  // the learner has deferred or silenced help must be refused BY THE DEVICE (no vibration).
  step("request"); press(BTN_REQUEST, 80); endStep();
  step("offer_l3"); cmd(R"({"source":"app","id":1,"cmd":"offer","level":3})"); tick(2000); endStep();
  step("request_clears_offer"); press(BTN_REQUEST, 80); endStep();
  step("defer"); press(BTN_DEFER, 80); endStep();
  step("offer_while_deferred"); cmd(R"({"source":"app","id":2,"cmd":"offer","level":2})"); tick(1000); endStep();
  step("defer_expires"); tick(121000); endStep();
  step("silence_on"); press(BTN_SILENCE, 80); endStep();
  step("offer_while_silenced"); cmd(R"({"source":"app","id":3,"cmd":"offer","level":1})"); tick(1000); endStep();
  step("silence_off"); press(BTN_SILENCE, 80); endStep();

  // Live config from the app, then check the device really uses it (30 s defer, single pulse, dim LED).
  step("config_from_app"); cmd(R"({"source":"app","id":4,"cmd":"config","pattern":"single","vib_ms":500,"vib_strength":200,"defer_s":30,"brightness":128,"transport":"ws"})"); tick(1500); endStep();
  step("defer_after_config"); press(BTN_DEFER, 80); endStep();
  step("offer_single_pattern"); tick(31000); cmd(R"({"source":"app","id":5,"cmd":"offer","level":4})"); tick(2000); endStep();
  step("led_off"); cmd(R"({"source":"app","id":6,"cmd":"led_off"})"); tick(50); endStep();
  step("defer_again"); press(BTN_DEFER, 80); endStep();
  step("defer_cancel"); press(BTN_DEFER, 80); endStep();         // DEFER is a toggle: a second press ends it
  step("offer_after_cancel"); cmd(R"({"source":"app","id":15,"cmd":"offer","level":2})"); tick(1000); endStep();

  // The serial console: a valid "set", a broken one, and the "pins" report.
  step("serial_console_set"); typeSerial("set defer_s 45\n"); tick(1000); endStep();
  step("serial_console_bad"); typeSerial("set defer_s\n"); typeSerial("blah\n"); endStep();
  step("serial_pins"); typeSerial("pins\n"); printModes(); press(BTN_REQUEST, 80); endStep();

  // Button wiring: switch to active-LOW (buttons to GND) and back; a press must still count once.
  step("btn_active_low"); buttonsIdle(false); typeSerial("set btn_high 0\n");   // rewired to GND in the same instant
    printModes(); tick(1000); press(BTN_REQUEST, 80); endStep();
  step("btn_active_high"); buttonsIdle(true); cmd(R"({"source":"app","id":16,"cmd":"config","btn_high":1})");
    printModes(); tick(1000); press(BTN_REQUEST, 80); endStep();

  // The DEFER+SILENCE hold (single -> pulses), app sync, then pulses -> burst.
  step("combo_hold"); comboHold(1000); endStep();
  step("sync_silenced"); cmd(R"({"source":"app","id":7,"cmd":"sync","silenced":true,"defer_s":0})"); endStep();
  step("offer_after_sync"); cmd(R"({"source":"app","id":8,"cmd":"offer","level":2})"); endStep();
  step("sync_clear"); cmd(R"({"source":"app","id":9,"cmd":"sync","silenced":false,"defer_s":0})"); endStep();
  step("offer_pulses_l3"); cmd(R"({"source":"app","id":17,"cmd":"offer","level":3})"); tick(2000);
    cmd(R"({"source":"app","id":18,"cmd":"led_off"})"); endStep();
  step("combo_to_burst"); comboHold(1500); endStep();            // burst lasts ~1.5 s

  // Small commands: blink, ping, and a command the device does not know (it must still ack it).
  step("blink"); cmd(R"({"source":"app","id":10,"cmd":"blink","led":"green"})"); endStep();
  step("ping"); cmd(R"({"source":"app","id":11,"cmd":"ping"})"); endStep();
  step("unknown_cmd"); cmd(R"({"source":"app","id":12,"cmd":"dance"})"); endStep();

  // Transport switch: Wi-Fi -> USB serial -> Wi-Fi, then the dial and a disconnect.
  step("to_serial"); cmd(R"({"source":"app","id":13,"cmd":"config","transport":"serial"})"); tick(1000); endStep();
  step("serial_json_cmd"); typeSerial("{\"source\":\"app\",\"id\":14,\"cmd\":\"ping\"}\n"); endStep();
  step("serial_request"); press(BTN_REQUEST, 80); endStep();
  step("to_ws"); typeSerial("transport ws\n"); tick(1000); ws.fire(WStype_CONNECTED); tick(50); endStep();
  step("dial_high"); g_pin[POT] = 100; tick(400); endStep();     // dial reads inverted: turned clockwise = low ADC
  step("disconnect"); ws.fire(WStype_DISCONNECTED); tick(2100); endStep();
  std::printf("## end\nWS_BEGINS %d WS_DISCONNECTS %d\n", ws.begins, ws.disconnects);
  return 0;
}
