#pragma once
#include "Arduino.h"
#define WIFI_STA 1
struct WiFiStub { void mode(int) {} void begin(const char*, const char*) {} };
extern WiFiStub WiFi;
