# Self-test firmware skeleton (not run on hardware)

Portable C99, no ESP-IDF: `selftest.c` implements ../../design/selftest-spec.md against the function table in `selftest.h`; `test_host.c` is a simulated board with injectable faults. `make && ./test_host` (gcc, -Werror, ASan, UBSan).

- What the host test shows: each listed fault gives the specified code, nothing closes on it, the wrong-OTP cases never pulse, and a zeroed report never closes. The model was written by the same author as the code, from the same spec: **it does not prove the hardware.**
- `st_close_allowed()` is the only gate to GV14_EN. NOT_TESTED is never a pass. The button override (B31) covers only an untested precharge pair, never a failure.
- Thresholds marked TBD (pack 9-15 V, plausibility) and all timings need the bench.
- `mutate.py`: 78 deliberate breaks of the code must fail the host test (134 checks, 2026-12-02); 4 survive (the latched-fault check, where a second layer also stops two of them; 1 is equivalent: -1 has every bit set; the brown-out record's magic word, redundant with its checksum). They are redundant, not untested paths.
- Not done here: the ESP side is a draft in ../esp; 100 ms-rest budgets, thresholds.

## Audit against selftest-spec.md rev B, and changes (2026-12-02)

Nothing here has run on hardware. "Tested" = the host model (`test_host.c`) and the mutation run; the model was written from the same spec as the code. Lines are `selftest.c` unless named.

### Checks (spec 2)
| ID | Status | Where | Gap |
|---|---|---|---|
| B0 | partly; host-tested (brown-outs) | :81; `st_boot_aux.c` :4 | 3V3 always "ok" (no 3V3 ADC on rev B, `hal_esp.c` :140); USB present and LED-rail-off not checked |
| B1 | OTP table: host-tested + mutants | :85-87; `esp/main/otp_table.h` (42 rows, regenerated 2026-12-02: identical to bq76952.md 7.3) | **device number (0x0001 DEVICE_NUMBER, TRM SLUUBY2B Table 12-23) not read: the TRM gives no expected value ⚠️ read once at bring-up, then pin it**; data-memory CRC not checked |
| B1a | host-tested + mutants | :84 | |
| B1b | host-tested + mutants | :96-97 | |
| B2 | ranges host-tested | :88-91 | NTC "spread < 10 K" not implemented (BQ temps and ESP mV are on different scales); AC_SENSE, IMD, shunt not part of B2 |
| G0-G4, C0-C4 | host-tested + mutants | :33-47 (`path`) | |
| P1, P2, P4, P3 | host-tested + mutants | :62-75 | |
| L1, P4L | host-tested + mutants | :99-101, :56-60 | LED rail "off" not testable (spec says so) |
| V1 | host-tested | :104 | `h_inv` uses a 30 ms task delay, not a hardware timer (`hal_esp.c` :156) |
| S1 | host-tested (current with all open, both signs; OC flag) | :136, :141 | shunt scale and SH_OC polarity unknown (bench) |
| R1 | host-tested + mutants | :137-139 | |
| I1r | host-tested + mutants | :107-110 | |
| M1 | host-tested | :113 | ESP side: `ac_hum_60hz`/`on_charger` never set, so M1 stays not_tested on the board |
| M2 | host-tested | :114 | ESP side: no stored r0, IMD ADC not read: stays not_tested |
| spec 4 retry after 60 s | **added**, host-tested + mutants | `st_retry_precharge` :165; `esp/main/main.c` | |

### Reactions (spec 5)
| Condition | Status | Where |
|---|---|---|
| boot failure: no close, latched | host-tested | `put`/`latch`, `st_close_allowed` :124 |
| SNS_GV14 low, no command: E_X2 | host-tested | :137 |
| ... then RST_SHUT high > 1 s, log first | **added**: `st_needs_bq_shutdown` :171 (host-tested), `h_shutdown` (`hal_esp.c` :185), called after the log write in `main.c` ⚠️ bench I6 |
| E_WELD after the 60 s grace | host-tested | :140 |
| ALERT: drop both, latched | host-tested | :135 |
| ... until re-qualified (cells >= 3.00 V) | **added**: `st_clear_checked` :160, host-tested + mutants. Not wired to a button yet (no long-press handling in esp/) |
| OTP mismatch, never rewrite OTP | host-tested; no OTP write exists | |
| BQ silent 3 x 100 ms | host-tested + mutants | `st_link` :147 |
| failed 1 Hz sample | host-tested | :135 |
| SPI errors > 1 % / 10 s | host-tested (`st_rate.c`) | `main.c` feeds it |
| E_PUMP (P4L) | host-tested | :59 |

### Reporting (spec 6)
| Item | Status |
|---|---|
| `/status` JSON | `st_json` :153; content and truncation now host-tested. **No Wi-Fi/HTTP server** |
| `/log` | `st_log.c` host-tested; NVS storage (`log_nvs.c`) untested. No HTTP |
| `/selftest` on request | missing |
| USB console: boot summary line | **added**: `st_summary` :178 (host-tested + mutants), printed first in `main.c`. JSON once per second on request: missing |
| LED board: red E + ID, amber = not tested, never green while untested | **added**: `st_indicate` :172, host-tested + mutants. No LED code set yet (spec 7: open), so nothing drives it |
| Button short press: last fault 5 s | missing |

### Pins: `hal_esp.c` vs the netlist (`kicad-cli sch export netlist`, hw/bms.kicad_sch, 2026-12-02)
All 29 GPIO numbers and the ADC channels match U501 (GPIO43 = TXD0 = LED_DATA, GPIO44 = RXD0 = PRE_PUMP). BQ U401: cells 1, 2, 3, 16 (VC3-VC15 tied), TS1, TS3, DFETOFF thermistors, TS2 = wake: matches `otp_table.h` and the `h_sample` command codes (TRM 0x14/16/18/32, 0x34, 0x36, 0x70/0x74/0x6C). Found and fixed:
1. **SNS_GV14 and SNS_RLY were read with the wrong polarity.** Q803/Q1003 (BSS138, gate from X2 / relay drain through 47 k) pull the pin LOW when the node is high (parts/self-test.md 5: "H = node high = GPIO low"). The HAL used the raw level, so a healthy board failed G0/C0 at every boot and, in service, a closed coil would have read as open. Now `st_inputs_from_pins` (`st_boot_aux.c` :13, host-tested + 4 mutants).
2. **INV_STATE** had no pull-up and the wrong sense: the s11 sheet note says the ESP32 pull-up wets pole B and "LOW = set". Pull-up on, low = set.
3. **BQ_ALERT floats**: OTP ALERT Pin Config 0x82 = active low, tri-state when high, no BQ pull-up (TRM SLUUBY2B Table 13-8, p. 145), and the netlist has no pull-up on BQ_ALERT or BQ_ALERT_U (only R512 1 k in series). The HAL had no pull-up: ALERT would read random. Internal pull-up now on. ⚠️ esp32-pinmap.md says "external pull-up to 3V3": hardware/doc mismatch for pcb to settle.
4. **Console**: the IDF default console is UART0, whose TX is GPIO43 = LED_DATA. Added `esp/sdkconfig.defaults` with the USB Serial/JTAG console (spec 6 says USB). The ROM boot print on GPIO43 remains (accepted in the pinmap).
5. Not firmware, for pcb: esp32-pinmap.md says PRE_EN1 has "plus 100 k external pull-down"; the netlist has only R903 (10 k to Q903 base) on PRE_EN1.

### Counts
`pio run` (fresh build, -Wall -Wextra -Werror, sdkconfig.defaults applied): **SUCCESS**, flash 290,741 B (27.7 %), RAM 19,044 B.
`make && ./test_host`: **134 checks, 0 failures** (was 112). `python3 mutate.py`: **78 mutants, 4 survive**, the same 4 as before (all redundant or equivalent, see above).

### Open
- E_WELD grace is counted from boot (or a precharge retry) in `main.c`: P3 leaves LOAD+ charged, so if the bus capacitors hold more than B+ - 2 V for 60 s with no load, the board latches E_WELD a minute after boot. Bench the bleed time (WELD_GRACE_MS is TBD).
- Device number expected value, DM CRC, B2 NTC spread, M1/M2 on the board, Wi-Fi/HTTP, button long/short press, ALERT as an interrupt, inverter-coil hardware timer.
