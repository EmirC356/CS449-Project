// Host-test stub of the ESP32 WiFi library: every call does nothing. The connection itself is
// simulated in WebSocketsClient.h (the harness fires WStype_CONNECTED when it wants).
#pragma once
#include "Arduino.h"
#define WIFI_OFF 0
#define WIFI_STA 1
#define WIFI_POWER_11dBm 44
struct WiFiStub { void mode(int) {} void begin(const char*, const char*) {} void setTxPower(int) {} void setSleep(bool) {} };
extern WiFiStub WiFi;
