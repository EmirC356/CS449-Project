// Host-test stub of the ESP32 Preferences (NVS flash) library: an in-memory key/value store.
// Only the calls the firmware uses are provided. The test can preset or read values through `store`.
#pragma once
#include <map>
#include <string>

class Preferences {
 public:
  static std::map<std::string, bool>& store() { static std::map<std::string, bool> s; return s; }
  bool begin(const char*, bool = false) { return true; }
  void end() {}
  bool getBool(const char* key, bool def = false) {
    auto it = store().find(key);
    return it == store().end() ? def : it->second;
  }
  size_t putBool(const char* key, bool v) { store()[key] = v; return 1; }
  bool clear() { store().clear(); return true; }
};
