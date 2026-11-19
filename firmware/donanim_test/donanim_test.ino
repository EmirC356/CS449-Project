// DONANIM TESTI: Wi-Fi yok, sadece parcalarin dogru takildigini kontrol eder.
// Arduino IDE > Tools > Serial Monitor, hiz: 115200.
//
// Baglanti plani (docs/donanim_baglanti_rehberi.html):
//   Request butonu  -> GPIO 25      RGB LED kirmizi -> GPIO 16 (220 ohm uzerinden)
//   Defer butonu    -> GPIO 26      RGB LED yesil   -> GPIO 17 (220 ohm uzerinden)
//   Silence butonu  -> GPIO 27      RGB LED mavi    -> GPIO 18 (220 ohm uzerinden)
//   Titresim modulu -> GPIO 19      Potansiyometre  -> GPIO 34 (orta bacak)
//
// Beklenen davranis:
//   Acilista LED sirayla KIRMIZI, YESIL, MAVI yanar, sonra motor kisa titrer.
//   Request -> LED sari + kisa titresim | Defer -> LED yesil | Silence -> LED mavi
//   Potansiyometreyi cevirince Serial Monitor'da "Guven: 1..5" degisir.

const int BTN_REQUEST = 25;
const int BTN_DEFER   = 26;
const int BTN_SILENCE = 27;
const int LED_R = 16;
const int LED_G = 17;
const int LED_B = 18;
const int VIBRO = 19;
const int POT   = 34;   // ADC1 pini: Wi-Fi acikken de calisir

// LED renkleri ters cikiyorsa (acilista hepsi yaniyor, "kapali"da yaniyorsa)
// elinizdeki LED ortak ANOT'tur: ortak bacagi GND yerine 3V3'e takin ve bunu true yapin.
const bool COMMON_ANODE = false;

const int BUTTONS[3] = {BTN_REQUEST, BTN_DEFER, BTN_SILENCE};
const char* NAMES[3] = {"REQUEST", "DEFER", "SILENCE"};
int lastState[3] = {HIGH, HIGH, HIGH};
unsigned long lastChange[3] = {0, 0, 0};
int lastLevel = -1;

void setColor(bool r, bool g, bool b) {
  digitalWrite(LED_R, r != COMMON_ANODE);
  digitalWrite(LED_G, g != COMMON_ANODE);
  digitalWrite(LED_B, b != COMMON_ANODE);
}

void vibrate(int ms) {
  digitalWrite(VIBRO, HIGH);
  delay(ms);
  digitalWrite(VIBRO, LOW);
}

void setup() {
  Serial.begin(115200);
  delay(500);
  for (int i = 0; i < 3; i++) pinMode(BUTTONS[i], INPUT_PULLUP);
  pinMode(LED_R, OUTPUT);
  pinMode(LED_G, OUTPUT);
  pinMode(LED_B, OUTPUT);
  pinMode(VIBRO, OUTPUT);
  digitalWrite(VIBRO, LOW);

  Serial.println("\n=== DONANIM TESTI ===");
  Serial.println("LED: KIRMIZI olmali");  setColor(1, 0, 0); delay(800);
  Serial.println("LED: YESIL olmali");    setColor(0, 1, 0); delay(800);
  Serial.println("LED: MAVI olmali");     setColor(0, 0, 1); delay(800);
  setColor(0, 0, 0);
  Serial.println("Titresim: motor simdi titremeli");
  vibrate(400);
  Serial.println("Hazir. Butonlara basin, potansiyometreyi cevirin.");
}

void loop() {
  unsigned long now = millis();

  for (int i = 0; i < 3; i++) {
    int s = digitalRead(BUTTONS[i]);
    if (s != lastState[i] && now - lastChange[i] > 40) {   // 40 ms debounce
      lastChange[i] = now;
      lastState[i] = s;
      if (s == LOW) {                                      // basildi
        Serial.print("Buton: ");
        Serial.println(NAMES[i]);
        if (i == 0) { setColor(1, 1, 0); vibrate(150); }   // Request: sari + titresim
        if (i == 1) { setColor(0, 1, 0); }                 // Defer: yesil
        if (i == 2) { setColor(0, 0, 1); }                 // Silence: mavi
      }
    }
  }

  static unsigned long lastPot = 0;
  if (now - lastPot > 150) {
    lastPot = now;
    int raw = analogRead(POT);                // 0..4095
    int level = 1 + raw * 5 / 4096;           // 1..5
    if (level > 5) level = 5;
    if (level != lastLevel) {
      lastLevel = level;
      Serial.print("Guven: ");
      Serial.print(level);
      Serial.print("   (ham deger ");
      Serial.print(raw);
      Serial.println(")");
    }
  }
}
