# Self-test firmware skeleton (not run on hardware)

Portable C99, no ESP-IDF: `selftest.c` implements ../../design/selftest-spec.md against the function table in `selftest.h`; `test_host.c` is a simulated board with injectable faults. `make && ./test_host` (gcc, -Werror, ASan, UBSan).

- What the host test shows: each listed fault gives the specified code, nothing closes on it, the wrong-OTP cases never pulse, and a zeroed report never closes. The model was written by the same author as the code, from the same spec: **it does not prove the hardware.**
- `st_close_allowed()` is the only gate to GV14_EN. NOT_TESTED is never a pass. The button override (B31) covers only an untested precharge pair, never a failure.
- Thresholds marked TBD (pack 9-15 V, plausibility) and all timings need the bench.
- `mutate.py`: 62 deliberate breaks of the code must fail the host test (112 checks); 4 survive (the latched-fault check, where a second layer also stops two of them; 1 is equivalent: -1 has every bit set; the brown-out record's magic word, redundant with its checksum). They are redundant, not untested paths.
- Not done here: the ESP side is a draft in ../esp; 100 ms-rest budgets, thresholds.
