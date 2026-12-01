# ESP-IDF side of the self-test (draft, never run on hardware)

`main/hal_esp.c` implements `../selftest/selftest.h` for rev B pins; `main/main.c` runs the boot test, prints JSON and closes nothing. To build: copy `selftest.[ch]` next to it and `pio run` (PlatformIO 6, espressif32 6.13, ESP-IDF 5.5, **Python 3.12**: the IDF packages don't build on 3.14). Built clean with -Wall -Wextra -Werror on 2026-12-01 (273 kB flash, first version).

Found by reading, not by the compiler: RMT driver calls are not allowed in a critical section; an RMT channel owns its pin, so plain GPIO writes stop working (channels are now made per pulse and deleted); an unusable sample must never count as a low (now < 0).

**Stubs and TODO, each makes a check read "not tested" or fail, never pass:** LOAD+ channel and scale, NTCs, IMD, 3V3, brown-out count, cell map, the whole OTP table (only 4 of ~45 rows, no H2 registers), shunt frame (returns "no frame": E_SHUNT after 3), LED frames, hardware timer for the inverter coil, NVS log, Wi-Fi. Timing (RMT start latency, BQ command times, REG2 off/on) is TBD on the bench. **CONFIG_UPDATE stops the BQ protections, so the pulse steps must run with the contactor open.**
