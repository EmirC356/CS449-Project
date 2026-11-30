// Host-test stub of the ESP32 SoC register header: register writes are ignored on the PC.
#pragma once
#define WRITE_PERI_REG(addr, val) ((void)(addr), (void)(val))
#define READ_PERI_REG(addr) ((void)(addr), 0u)
