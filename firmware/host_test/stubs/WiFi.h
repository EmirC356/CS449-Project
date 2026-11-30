#pragma once
#include "Arduino.h"
#define WIFI_OFF 0
#define WIFI_STA 1
#define WIFI_POWER_11dBm 44
struct WiFiStub { void mode(int) {} void begin(const char*, const char*) {} void setTxPower(int) {} void setSleep(bool) {} };
extern WiFiStub WiFi;
