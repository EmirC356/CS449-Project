// Calibrated AI Feedback: study device firmware v2 (real-time, reconfigurable).
//
// Why this firmware exists (instructor note, Nov 2026): the hardware must play an ACTIVE role
// and respond in real time when the interaction scenario or the signal behaviour/protocol is
// changed during the demo. So the device is not a remote control for the laptop:
//
//   * It OWNS the learner's help state: Silence (on/off) and the Defer timer run on the ESP32.
//     The LED shows that state immediately, without waiting for the laptop, and the device
//     tells the app what the state is (the app follows the device, not the other way round).
//   * It FILTERS the AI: an offer that arrives while the learner has deferred or silenced help
//     is refused by the device ({"event":"offer_blocked"}), so no vibration ever reaches them.
//   * It ENCODES the help level in touch: L1 = 1 pulse ... L4 = 4 pulses (tacton, Brewster &
//     Brown 2004), so the learner feels how deep the offered help is without looking away.
//   * Its signal behaviour can be CHANGED LIVE, three ways, and every change is reported back:
//       1. from the app      {"cmd":"config","vib_ms":500,"pattern":"pulses","defer_s":30,...}
//       2. from the serial console   set defer_s 30 | set pattern single | transport serial | get
//       3. on the device itself      hold DEFER + SILENCE for 2 s -> next haptic pattern
//   * Its transport can be switched live between Wi-Fi WebSocket and USB serial
//     (serial mode needs demo/serial_bridge.py on the laptop). The choice is saved in flash, so a
//     device switched to Wi-Fi can be unplugged and powered anywhere (power bank, another laptop)
//     and it comes back on Wi-Fi. Plugging it into a laptop that runs serial_bridge.py brings it
//     back to USB serial: the bridge sends "transport serial" when it opens the port.
//   * Every command from the app with an "id" is acknowledged ({"event":"ack","id":..}), so the
//     app can measure the round-trip latency (evidence for the "< 1 s" response claim).
//
// Wiring: same as firmware/donanim_test (docs/donanim_baglanti_rehberi.html).
//   Request -> GPIO25   Defer -> GPIO26   Silence -> GPIO27   (buttons to GND, internal pull-up)
//   RGB LED R/G/B -> GPIO16/17/18 (220 ohm each)   Vibration module IN -> GPIO19
//   Potentiometer middle leg -> GPIO34 (ADC1, works with Wi-Fi on)
//
// Device -> app events (JSON, "source":"esp32"):
//   hello {fw, cfg, silenced, defer_left_s}   on every (re)connect; the app adopts this state
//   request {seq}              on press (fast path)
//   defer {seq, defer_s}       on release (so a DEFER+SILENCE hold is not a defer)
//   silence {seq, silenced}    on release; silenced = new state
//   confidence {value 1..5}    dial moved and stable for 250 ms
//   state {defer:"ended"}      defer timer expired on the device
//   offer_blocked {level, reason}
//   config {cfg, by}           after any config change (by = app | serial | device)
//   ack {id, cmd}              for every command that carries an id
// App -> device commands ("cmd"):
//   offer {level}              offer waiting: yellow breathing LED + haptic pattern
//   blink {led, vibrate?}      short flash (green = hint delivered / solved)
//   led_on {led} / led_off     led_off clears a waiting offer
//   sync {silenced, defer_s}   the app resets state between tasks
//   config {...}               vib_ms, vib_strength, pattern (off|single|pulses), defer_s,
//                              brightness, dial (0|1), transport (ws|serial)
//   ping {id}                  latency test; answered by ack
//
// Libraries: "WebSockets" by Markus Sattler. Board: "ESP32 Dev Module" (Espressif esp32 core).

#include <WiFi.h>
#include <WebSocketsClient.h>
#include <Preferences.h>
#include "soc/soc.h"
#include "soc/rtc_cntl_reg.h"

// ---- edit these (or put them in gitignored wifi_config.h) ----
#if __has_include("wifi_config.h")
#include "wifi_config.h"
#else
const char* WIFI_SSID   = "YOUR_WIFI_OR_HOTSPOT";
const char* WIFI_PASS   = "YOUR_PASSWORD";
const char* SERVER_IP   = "192.168.1.10";   // laptop IP, printed by demo/server.py
#endif
const uint16_t SERVER_PORT = 8765;
const bool COMMON_ANODE = true;             // see firmware/donanim_test
// --------------------

const char* FW_VERSION = "2.0";

const int BTN_REQUEST = 25, BTN_DEFER = 26, BTN_SILENCE = 27;
const int LED_R = 16, LED_G = 17, LED_B = 18;
const int VIBRO = 19;
const int POT   = 34;

const unsigned long DEBOUNCE_MS = 30;
const unsigned long COMBO_MS    = 2000;     // DEFER + SILENCE hold

// ------------------------------------------------------------------ config
enum Pattern { PAT_OFF = 0, PAT_SINGLE = 1, PAT_PULSES = 2, PAT_BURST = 3 };
const char* PATTERN_NAMES[] = {"off", "single", "pulses", "burst"};

struct Config {
  int vibMs       = 600;    // length of one vibration pulse (single) / base unit (pulses & burst)
  int vibStrength = 255;    // PWM duty 0..255
  int pattern     = PAT_BURST;
  int deferS      = 120;    // Defer = no offers for this many seconds
  int brightness  = 255;    // LED PWM 0..255
  bool dial       = true;   // send confidence from the potentiometer
  bool serialMode = true;   // false = Wi-Fi WebSocket, true = USB serial (+ demo/serial_bridge.py); saved in flash
  bool btnHigh    = true;   // false = active-LOW (INPUT_PULLUP), true = active-HIGH (INPUT_PULLDOWN)
} cfg;

// ------------------------------------------------------------------ state
Preferences prefs;                // flash storage: the transport choice survives a power cycle
WebSocketsClient ws;
bool wsConnected = false;
bool wsBegun = false;             // ws.begin() has run (ws.loop/disconnect only after that)
bool wifiAtBoot = false;          // saved choice is Wi-Fi: start it from loop() shortly after boot
const unsigned long WIFI_BOOT_DELAY_MS = 1500;
unsigned long seq = 0;

bool silenced = false;
unsigned long deferUntil = 0;     // millis; 0 = not deferred
bool offerPending = false;

struct Btn { int pin; int stable; int reading; unsigned long changed; unsigned long downAt; };
Btn btns[3] = {{BTN_REQUEST, HIGH, HIGH, 0, 0}, {BTN_DEFER, HIGH, HIGH, 0, 0}, {BTN_SILENCE, HIGH, HIGH, 0, 0}};
bool comboFired = false;

int lastConf = -1, candConf = -1;
unsigned long candConfAt = 0;

// LED flash override
int flashR = 0, flashG = 0, flashB = 0;
unsigned long flashUntil = 0;

// non-blocking vibration player: alternating on/off durations
int vibSteps[16]; int vibCount = 0, vibIndex = 0; unsigned long vibNext = 0;

String serialLine;

// ------------------------------------------------------------------ tiny JSON helpers
// Messages are small and flat, so a full JSON library is not needed.
String jStr(const String& m, const char* key) {
  String k = String("\"") + key + "\"";
  int i = m.indexOf(k);
  if (i < 0) return "";
  i = m.indexOf(':', i + k.length());
  if (i < 0) return "";
  i++;
  while (i < (int)m.length() && m[i] == ' ') i++;
  if (i >= (int)m.length()) return "";
  if (m[i] == '"') {
    int e = m.indexOf('"', i + 1);
    return e < 0 ? "" : m.substring(i + 1, e);
  }
  int e = i;
  while (e < (int)m.length() && m[e] != ',' && m[e] != '}') e++;
  String v = m.substring(i, e);
  v.trim();
  return v;
}
bool jHas(const String& m, const char* key) { return m.indexOf(String("\"") + key + "\"") >= 0; }
long jInt(const String& m, const char* key, long def) { String v = jStr(m, key); return v.length() ? v.toInt() : def; }
bool jBool(const String& m, const char* key) { String v = jStr(m, key); return v == "true" || v == "1"; }

// ------------------------------------------------------------------ output
void sendRaw(const String& body) {   // body without braces
  String msg = String("{\"source\":\"esp32\",") + body + ",\"ms\":" + millis() + "}";
  if (cfg.serialMode) Serial.println(msg);          // serial_bridge.py forwards JSON lines
  else if (wsConnected) ws.sendTXT(msg);
  if (!cfg.serialMode) { Serial.print("# out "); Serial.println(msg); }
}
void sendEvent(const char* name, const String& extra) {
  String body = String("\"event\":\"") + name + "\",\"seq\":" + (++seq);
  if (extra.length()) body += "," + extra;
  sendRaw(body);
}
String cfgJson() {
  return String("{\"vib_ms\":") + cfg.vibMs + ",\"vib_strength\":" + cfg.vibStrength +
         ",\"pattern\":\"" + PATTERN_NAMES[cfg.pattern] + "\",\"defer_s\":" + cfg.deferS +
         ",\"brightness\":" + cfg.brightness + ",\"dial\":" + (cfg.dial ? 1 : 0) +
         ",\"btn_high\":" + (cfg.btnHigh ? 1 : 0) +
         ",\"transport\":\"" + (cfg.serialMode ? "serial" : "ws") + "\"}";
}
void sendConfig(const char* by) { sendEvent("config", String("\"cfg\":") + cfgJson() + ",\"by\":\"" + by + "\""); }
bool deferred(unsigned long now);
void sendHello() {   // carries the device's own state: after a reconnect the app adopts it
  unsigned long now = millis();
  long left = deferred(now) ? (long)(deferUntil - now + 999) / 1000 : 0;
  sendEvent("hello", String("\"fw\":\"") + FW_VERSION + "\",\"cfg\":" + cfgJson() +
            ",\"silenced\":" + (silenced ? "true" : "false") + ",\"defer_left_s\":" + left);
}
void info(const String& s) { Serial.print("# "); Serial.println(s); }   // '#' lines are ignored by the bridge

void writeLed(int pin, int v) {
  v = v * cfg.brightness / 255;
  analogWrite(pin, COMMON_ANODE ? 255 - v : v);
}
void setRGB(int r, int g, int b) { writeLed(LED_R, r); writeLed(LED_G, g); writeLed(LED_B, b); }
void flashLed(int r, int g, int b, int ms) { flashR = r; flashG = g; flashB = b; flashUntil = millis() + ms; }

void playVibration(const int* steps, int n) {
  vibCount = min(n, 16);
  for (int i = 0; i < vibCount; i++) vibSteps[i] = steps[i];
  vibIndex = 0;
  vibNext = 0;   // start now
}
void vibrateOnce(int ms) { int s[1] = {ms}; playVibration(s, 1); }
void vibrateLevel(int level) {
  if (cfg.pattern == PAT_OFF) return;
  if (cfg.pattern == PAT_SINGLE || level < 1) { vibrateOnce(cfg.vibMs); return; }
  int s[16]; int n = 0;
  if (cfg.pattern == PAT_BURST) {
    int on = max(250, cfg.vibMs * 3 / 4);
    for (int i = 0; i < 4; i++) { s[n++] = on; s[n++] = 90; }
    playVibration(s, n - 1);   // 4 long full-torque pulses (450 ms on / 90 ms off at default 600 ms)
    return;
  }
  int on = max(120, cfg.vibMs / 2);
  for (int i = 0; i < min(level, 4); i++) { s[n++] = on; s[n++] = 140; }
  playVibration(s, n - 1);   // drop the trailing pause
}
void updateVibration(unsigned long now) {
  if (now < vibNext) return;
  if (vibIndex >= vibCount) { analogWrite(VIBRO, 0); return; }
  bool on = (vibIndex % 2 == 0);
  analogWrite(VIBRO, on ? cfg.vibStrength : 0);
  vibNext = now + vibSteps[vibIndex];
  vibIndex++;
}

bool deferred(unsigned long now) { return deferUntil != 0 && (long)(deferUntil - now) > 0; }

void updateLed(unsigned long now) {
  if (now < flashUntil) { setRGB(flashR, flashG, flashB); return; }
  if (offerPending) {                                // yellow "breathing": an offer is waiting
    int phase = now % 1600; int v = phase < 800 ? phase : 1600 - phase;
    int k = 40 + v * 215 / 800;
    setRGB(k, k * 3 / 4, 0);
    return;
  }
  if (silenced) { setRGB(0, 0, 255); return; }
  if (deferred(now)) { setRGB(0, 60, 0); return; }   // dim green while deferred
  if (!cfg.serialMode && !wsConnected) {             // no link: short red blink every 2 s
    setRGB(now % 2000 < 120 ? 255 : 0, 0, 0);
    return;
  }
  setRGB(0, 0, 0);
}

// ------------------------------------------------------------------ commands
void applyBtnMode() {
  int mode = cfg.btnHigh ? INPUT_PULLDOWN : INPUT_PULLUP;
  int idle = cfg.btnHigh ? LOW : HIGH;
  unsigned long now = millis();
  for (int i = 0; i < 3; i++) {
    pinMode(btns[i].pin, mode);
    btns[i].stable = idle;
    btns[i].reading = idle;
    btns[i].changed = now;
  }
}

void applyConfig(const String& m, const char* by) {
  if (jHas(m, "vib_ms"))       cfg.vibMs = constrain(jInt(m, "vib_ms", cfg.vibMs), 40, 2000);
  if (jHas(m, "vib_strength")) cfg.vibStrength = constrain(jInt(m, "vib_strength", cfg.vibStrength), 0, 255);
  if (jHas(m, "defer_s"))      cfg.deferS = constrain(jInt(m, "defer_s", cfg.deferS), 5, 600);
  if (jHas(m, "brightness"))   cfg.brightness = constrain(jInt(m, "brightness", cfg.brightness), 10, 255);
  if (jHas(m, "dial"))         cfg.dial = jBool(m, "dial");
  if (jHas(m, "btn_high"))     { cfg.btnHigh = jBool(m, "btn_high"); applyBtnMode(); }
  if (jHas(m, "pattern")) {
    String p = jStr(m, "pattern");
    for (int i = 0; i < 4; i++) if (p == PATTERN_NAMES[i]) cfg.pattern = i;
  }
  bool wantSerial = cfg.serialMode;
  if (jHas(m, "transport")) wantSerial = jStr(m, "transport") == "serial";
  sendConfig(by);                 // report on the old transport first
  bool switched = (wantSerial != cfg.serialMode);
  if (switched) setTransport(wantSerial);
  else vibrateLevel(2);           // let the person holding the device feel the new pattern
}

void handleCommand(const String& m) {
  String cmd = jStr(m, "cmd");
  if (!cmd.length()) return;
  unsigned long now = millis();
  if (cmd == "offer") {
    int level = jInt(m, "level", 1);
    if (silenced || deferred(now)) {
      sendEvent("offer_blocked", String("\"level\":") + level + ",\"reason\":\"" + (silenced ? "silenced" : "deferred") + "\"");
    } else {
      offerPending = true;
      vibrateLevel(level);
    }
  } else if (cmd == "blink") {
    String c = jStr(m, "led");
    if (c == "green") flashLed(0, 255, 0, 700);
    else if (c == "yellow") flashLed(255, 190, 0, 700);
    else if (c == "blue") flashLed(0, 0, 255, 700);
    else flashLed(255, 255, 255, 300);
    if (jHas(m, "vibrate")) vibrateOnce(jInt(m, "vibrate", cfg.vibMs));
  } else if (cmd == "led_off") {
    offerPending = false;
  } else if (cmd == "led_on") {
    if (jStr(m, "led") == "blue") silenced = true;
  } else if (cmd == "sync") {
    if (jHas(m, "silenced")) silenced = jBool(m, "silenced");
    if (jHas(m, "defer_s")) { long s = jInt(m, "defer_s", 0); deferUntil = s > 0 ? now + s * 1000UL : 0; }
    offerPending = false;
  } else if (cmd == "config") {
    applyConfig(m, "app");
  } else if (cmd == "ping") {
    // answered by the ack below
  } else {
    info("unknown cmd " + cmd);
  }
  if (jHas(m, "id")) sendEvent("ack", String("\"id\":") + jInt(m, "id", 0) + ",\"cmd\":\"" + cmd + "\"");
}

// ------------------------------------------------------------------ transport
void onWs(WStype_t type, uint8_t* payload, size_t length) {
  switch (type) {
    case WStype_CONNECTED:    wsConnected = true;  info("[ws] connected"); sendHello(); break;
    case WStype_DISCONNECTED: wsConnected = false; info("[ws] disconnected"); break;
    case WStype_TEXT: {
      String m; m.reserve(length);
      for (size_t i = 0; i < length; i++) m += (char)payload[i];
      handleCommand(m);
      break;
    }
    default: break;
  }
}

void startWifi() {
  vibCount = 0; vibIndex = 0; analogWrite(VIBRO, 0);
  setRGB(0, 0, 0);
  // Starting the radio (inside WiFi.mode) pulls this USB-powered box's supply below the brownout
  // threshold. Measured 2 Dec 2026, cold boots with Wi-Fi saved: detector off only -> 1/6 reached
  // Wi-Fi (silent watchdog resets); 80 MHz only -> 2/6 (brownout resets); BOTH -> 6/6.
  // The detector stays off from here on: the old "re-enable" (writing 1) never re-enabled it,
  // because the enable flag is bit 30. Real fix: bulk capacitor / separate 5 V supply (enclosure v2).
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);
  setCpuFrequencyMhz(80);                      // less current while the radio starts; plenty for this device
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_11dBm);           // lower peak current; plenty for classroom hotspot
  WiFi.setSleep(false);                        // low WebSocket latency
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  delay(50);                                   // as in the measured sequence
  ws.begin(SERVER_IP, SERVER_PORT, "/");
  ws.onEvent(onWs);
  ws.setReconnectInterval(2000);
  wsBegun = true;
  info(String("[wifi] connecting to ") + WIFI_SSID);
}

void setTransport(bool serial) {
  cfg.serialMode = serial;
  prefs.putBool("serial", serial);           // remembered after unplugging (power bank / another laptop)
  wifiAtBoot = false;                        // a switch during the boot delay replaces the pending Wi-Fi start
  if (serial) {
    if (wsBegun) ws.disconnect();
    wsConnected = false;
    WiFi.mode(WIFI_OFF);
    info("transport = serial (run demo/serial_bridge.py)");
  } else {
    startWifi();                             // reconnects; hello is sent on connect
    info("transport = ws");
  }
  if (serial) sendHello();
}

// Serial console (Arduino Serial Monitor, 115200, "Newline"):
//   help | get | test | set <key> <value> | transport ws|serial
// In serial transport mode the bridge sends JSON lines (starting with '{') on the same port.
void handleSerialLine(String line) {
  line.trim();
  if (!line.length()) return;
  if (line[0] == '{') { handleCommand(line); return; }
  if (line == "help") {
    info("get | test | set vib_ms 40..2000 | set vib_strength 0..255 | set pattern off|single|pulses|burst");
    info("set defer_s 5..600 | set brightness 10..255 | set dial 0|1 | transport ws|serial");
  } else if (line == "get") {
    info(cfgJson() + String(" silenced=") + silenced + " deferred=" + deferred(millis()) + " ws=" + wsConnected);
  } else if (line == "test") {
    flashLed(255, 0, 0, 300); vibrateLevel(3);
  } else if (line == "pins") {
    String s = String("pins(btn_high=") + (cfg.btnHigh ? 1 : 0) + "): ";
    for (int i = 0; i < 3; i++) {
      pinMode(btns[i].pin, INPUT_PULLUP); delayMicroseconds(200); int pu = digitalRead(btns[i].pin);
      pinMode(btns[i].pin, INPUT_PULLDOWN); delayMicroseconds(200); int pd = digitalRead(btns[i].pin);
      pinMode(btns[i].pin, cfg.btnHigh ? INPUT_PULLDOWN : INPUT_PULLUP);
      s += String("D") + btns[i].pin + "[PU=" + pu + ",PD=" + pd + "] ";
    }
    info(s);
  } else if (line.startsWith("set ")) {
    int sp = line.indexOf(' ', 4);
    if (sp < 0) { info("usage: set <key> <value>"); return; }
    String key = line.substring(4, sp), val = line.substring(sp + 1);
    val.trim();
    bool numeric = val.length() && (isDigit(val[0]) || val[0] == '-');
    String quoted = String("\"") + val + "\"";
    String json = String("{\"") + key + "\":" + (numeric ? val : quoted) + "}";
    applyConfig(json, "serial");
  } else if (line.startsWith("transport ")) {
    applyConfig(String("{\"transport\":\"") + line.substring(10) + "\"}", "serial");
  } else {
    info("unknown: " + line + " (type help)");
  }
}

// ------------------------------------------------------------------ inputs
void onPress(int i, unsigned long now) {
  if (i == 0) {                                  // REQUEST: fast path, on press
    offerPending = false;
    flashLed(255, 255, 255, 120);
    sendEvent("request", "");
  }
}
void onRelease(int i, unsigned long now) {
  if (comboFired) return;                        // part of a DEFER+SILENCE hold
  if (i == 1) {                                  // DEFER toggle
    offerPending = false;
    if (deferred(now)) {
      deferUntil = 0;
      sendEvent("defer", "\"defer_s\":0");
    } else {
      deferUntil = now + cfg.deferS * 1000UL;
      if (deferUntil == 0) deferUntil = 1;
      sendEvent("defer", String("\"defer_s\":") + cfg.deferS);
    }
  } else if (i == 2) {                           // SILENCE toggle
    silenced = !silenced;
    offerPending = false;
    sendEvent("silence", String("\"silenced\":") + (silenced ? "true" : "false"));
  }
}

void readButtons(unsigned long now) {
  int active = cfg.btnHigh ? HIGH : LOW;
  for (int i = 0; i < 3; i++) {
    Btn& b = btns[i];
    int r = digitalRead(b.pin);
    if (r != b.reading) { b.reading = r; b.changed = now; }
    if (now - b.changed > DEBOUNCE_MS && r != b.stable) {
      b.stable = r;
      if (r == active) { b.downAt = now; onPress(i, now); }
      else onRelease(i, now);
    }
  }
  bool deferDown = btns[1].stable == active, silenceDown = btns[2].stable == active;
  if (deferDown && silenceDown && !comboFired && now - max(btns[1].downAt, btns[2].downAt) > COMBO_MS) {
    comboFired = true;
    cfg.pattern = (cfg.pattern + 1) % 4;
    flashLed(255, 0, 255, 400);
    info(String("pattern -> ") + PATTERN_NAMES[cfg.pattern]);
    sendConfig("device");
    vibrateLevel(2);
  }
  if (!deferDown && !silenceDown) comboFired = false;
}

void readDial(unsigned long now) {
  static unsigned long last = 0;
  if (!cfg.dial || now - last < 50) return;
  last = now;
  int raw = 4095 - analogRead(POT);              // 0..4095 (clockwise = higher confidence 1..5)
  int level = constrain(1 + raw * 5 / 4096, 1, 5);
  if (level != candConf) { candConf = level; candConfAt = now; }
  if (candConf != lastConf && now - candConfAt > 250) {   // stable for 250 ms: no flicker at band edges
    lastConf = candConf;
    sendEvent("confidence", String("\"value\":") + lastConf);
  }
}

// ------------------------------------------------------------------ main
void setup() {
  Serial.begin(115200);
  delay(300);
  applyBtnMode();
  pinMode(LED_R, OUTPUT); pinMode(LED_G, OUTPUT); pinMode(LED_B, OUTPUT);
  pinMode(VIBRO, OUTPUT);
  analogWrite(VIBRO, 0);
  setRGB(0, 0, 0);
  info(String("Calibrated device fw ") + FW_VERSION + " (type help)");
  prefs.begin("calib", false);
  cfg.serialMode = prefs.getBool("serial", true);   // never saved yet -> USB serial, as before
  // Saved Wi-Fi: start it from loop() after WIFI_BOOT_DELAY_MS, so USB commands (the bridge's
  // "transport serial") are handled before the radio starts. See startWifi() for the power fix.
  if (!cfg.serialMode) { wifiAtBoot = true; info("transport = ws (saved choice), Wi-Fi starts shortly"); }
  else { info("transport = serial (ready)"); sendHello(); }
}

void loop() {
  unsigned long now = millis();
  if (wifiAtBoot && now >= WIFI_BOOT_DELAY_MS) { wifiAtBoot = false; startWifi(); }
  if (!cfg.serialMode && wsBegun) ws.loop();

  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') { handleSerialLine(serialLine); serialLine = ""; }
    else if (c != '\r' && serialLine.length() < 300) serialLine += c;
  }

  readButtons(now);
  readDial(now);

  if (deferUntil != 0 && !deferred(now)) {      // defer expired on the device
    deferUntil = 0;
    sendEvent("state", "\"defer\":\"ended\"");
  }

  updateVibration(now);
  updateLed(now);
}
