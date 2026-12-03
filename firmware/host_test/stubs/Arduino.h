// Minimal Arduino/ESP32 stand-in so the sketch compiles and runs on a PC (host test only).
// It mimics the parts of the ESP32 core the sketch uses, including how String + <number/bool>
// is resolved, but it is NOT the real core: a real build in the Arduino IDE is still needed.
#pragma once
#include <algorithm>
#include <cctype>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>

using std::max;   // the ESP32 core also brings std::min/std::max into scope
using std::min;

#define HIGH 1
#define LOW 0
#define INPUT 0x01
#define OUTPUT 0x03
#define INPUT_PULLUP 0x05
#define INPUT_PULLDOWN 0x09
#define constrain(amt, low, high) ((amt) < (low) ? (low) : ((amt) > (high) ? (high) : (amt)))

// Arduino's String, rebuilt on std::string: only the methods the sketch calls.
class String {
 public:
  std::string s;
  String() {}
  String(const char* c) : s(c ? c : "") {}
  String(const std::string& x) : s(x) {}
  explicit String(char c) : s(1, c) {}
  explicit String(unsigned char v) : s(std::to_string(v)) {}
  explicit String(int v) : s(std::to_string(v)) {}
  explicit String(unsigned int v) : s(std::to_string(v)) {}
  explicit String(long v) : s(std::to_string(v)) {}
  explicit String(unsigned long v) : s(std::to_string(v)) {}
  unsigned int length() const { return (unsigned int)s.size(); }
  char operator[](unsigned int i) const { return i < s.size() ? s[i] : 0; }
  int indexOf(char c, unsigned int from = 0) const { auto p = s.find(c, from); return p == std::string::npos ? -1 : (int)p; }
  int indexOf(const String& x, unsigned int from = 0) const { auto p = s.find(x.s, from); return p == std::string::npos ? -1 : (int)p; }
  String substring(unsigned int a) const { return a >= s.size() ? String() : String(s.substr(a)); }
  String substring(unsigned int a, unsigned int b) const { if (a > b) std::swap(a, b); if (a >= s.size()) return String(); return String(s.substr(a, b - a)); }
  void trim() { size_t a = s.find_first_not_of(" \t\r\n"); if (a == std::string::npos) { s.clear(); return; } s = s.substr(a, s.find_last_not_of(" \t\r\n") - a + 1); }
  long toInt() const { return std::strtol(s.c_str(), nullptr, 10); }
  bool startsWith(const String& p) const { return s.rfind(p.s, 0) == 0; }
  bool reserve(unsigned int n) { s.reserve(n); return true; }
  const char* c_str() const { return s.c_str(); }
  String& operator+=(const String& x) { s += x.s; return *this; }
  String& operator+=(const char* x) { s += x; return *this; }
  String& operator+=(char c) { s += c; return *this; }
  bool operator==(const String& x) const { return s == x.s; }
  bool operator==(const char* x) const { return s == x; }
  bool operator!=(const String& x) const { return s != x.s; }
};
// Same overload set as WString.h (StringSumHelper): bool is promoted to int, as on the board.
inline String operator+(const String& a, const String& b) { return String(a.s + b.s); }
inline String operator+(const String& a, const char* b) { return String(a.s + b); }
inline String operator+(const String& a, char b) { return String(a.s + b); }
inline String operator+(const String& a, unsigned char b) { return String(a.s + std::to_string(b)); }
inline String operator+(const String& a, int b) { return String(a.s + std::to_string(b)); }
inline String operator+(const String& a, unsigned int b) { return String(a.s + std::to_string(b)); }
inline String operator+(const String& a, long b) { return String(a.s + std::to_string(b)); }
inline String operator+(const String& a, unsigned long b) { return String(a.s + std::to_string(b)); }

// ---- hardware, driven by the test harness ----
// The sketch reads pins and time from these arrays/variables; host_main.cpp defines and sets them.
extern unsigned long g_now;
extern int g_pin[64];      // digitalRead / analogRead values
extern int g_pwm[64];      // last analogWrite value per pin
extern int g_mode[64];     // last pinMode per pin
inline unsigned long millis() { return g_now; }
inline void delay(unsigned long ms) { g_now += ms; }
inline void delayMicroseconds(unsigned int) {}
inline void pinMode(int p, int m) { g_mode[p] = m; }
inline int digitalRead(int p) { return g_pin[p]; }
inline int analogRead(int p) { return g_pin[p]; }
inline void analogWrite(int p, int v) { g_pwm[p] = v; }
inline bool isDigit(int c) { return std::isdigit(c) != 0; }
inline bool setCpuFrequencyMhz(unsigned int) { return true; }   // ESP32 core; nothing to do on the host

// USB serial: what the sketch prints goes to stdout (run_host_test.py reads it); `in` is the keyboard.
struct SerialStub {
  std::string in;   // bytes "typed" by the harness
  void begin(unsigned long) {}
  int available() { return (int)in.size(); }
  int read() { if (in.empty()) return -1; char c = in[0]; in.erase(0, 1); return c; }
  void print(const String& x) { std::printf("%s", x.c_str()); }
  void print(const char* x) { std::printf("%s", x); }
  void println(const String& x) { std::printf("%s\n", x.c_str()); }
  void println(const char* x) { std::printf("%s\n", x); }
};
extern SerialStub Serial;
