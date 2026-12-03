// Stand-in for "WebSockets" by Markus Sattler (same names and signatures the sketch uses).
// Sent text is printed as "WS> ..." lines; fire() lets the harness play the relay (connect,
// disconnect, or a command from the app). begins/disconnects are counted for the final check.
#pragma once
#include "Arduino.h"
typedef enum { WStype_ERROR, WStype_DISCONNECTED, WStype_CONNECTED, WStype_TEXT, WStype_BIN } WStype_t;
class WebSocketsClient {
 public:
  typedef std::function<void(WStype_t type, uint8_t* payload, size_t length)> WebSocketClientEvent;
  WebSocketClientEvent cb;
  int begins = 0, disconnects = 0;
  void begin(const char*, uint16_t, const char* = "/") { begins++; }
  void onEvent(WebSocketClientEvent e) { cb = e; }
  void setReconnectInterval(unsigned long) {}
  void loop() {}
  void disconnect() { disconnects++; }
  bool sendTXT(String& payload) { std::printf("WS> %s\n", payload.c_str()); return true; }
  // harness helpers
  void fire(WStype_t t, const std::string& text = "") { cb(t, (uint8_t*)text.data(), text.size()); }
};
