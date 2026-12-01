# Self-test firmware skeleton (not run on hardware)

Portable C99, no ESP-IDF: `selftest.c` implements ../../design/selftest-spec.md against the function table in `selftest.h`; `test_host.c` is a simulated board with injectable faults. `make && ./test_host` (gcc, -Werror, ASan, UBSan).

- What the host test shows: each listed fault gives the specified code, nothing closes on it, the wrong-OTP cases never pulse, and a zeroed report never closes. The model was written by the same author as the code, from the same spec: **it does not prove the hardware.**
- `st_close_allowed()` is the only gate to GV14_EN. NOT_TESTED is never a pass. The button override (B31) covers only an untested precharge pair, never a failure.
- Thresholds marked TBD (pack 9-15 V, plausibility) and all timings need the bench.
- `mutate.py`: 26 deliberate breaks of the code must fail the host test; 2 survive because a second layer also stops them (the latched-fault check covers the override and the IMD result), so they are redundant, not untested paths.
- Not done: the ESP-IDF HAL (RMT pulse, BQ I2C/SPI, NVS log, Wi-Fi JSON), L1 (LED) and S1 (shunt) checks, R1 readback, 100 ms-rest budgets, the E_PUMP rerun with LED frames.
