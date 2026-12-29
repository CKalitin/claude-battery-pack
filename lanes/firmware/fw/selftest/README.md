# Self-test firmware skeleton (not run on hardware)

Portable C99, no ESP-IDF: `selftest.c` implements ../../../pcb/bms/design/selftest-spec.md against the function table in `selftest.h`; `test_host.c` is a simulated board with injectable faults. `make && ./test_host` (gcc, -Werror, ASan, UBSan).

- What the host test shows: each listed fault gives the specified code, nothing closes on it, the wrong-OTP cases never pulse, and a zeroed report never closes. The model was written by the same author as the code, from the same spec: **it does not prove the hardware.**
- `st_close_allowed()` is the only gate to GV14_EN. NOT_TESTED is never a pass. The B31 override (close although the precharge pair was not tested) is not on the button: Chris, FW-2 2026-12-03, "Don't make clicking the button do anything potentially dangerous … That can be implemented on the site." Never for a failure.
- Thresholds marked TBD (pack 9-15 V, plausibility) and all timings need the bench.
- `mutate.py`: 78 deliberate breaks of the code must fail the host test (134 checks, 2026-12-02); 4 survive (the latched-fault check, where a second layer also stops two of them; 1 is equivalent: -1 has every bit set; the brown-out record's magic word, redundant with its checksum). They are redundant, not untested paths.
- Not done here: the ESP side is a draft in ../esp (Wi-Fi/HTTP and button added 2026-12-02, see the last section); 100 ms-rest budgets, thresholds.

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
| V1 | host-tested | :110 | `h_inv` uses a 30 ms task delay, not a hardware timer (`hal_esp.c` :188). Polarity fixed 2026-12-16: true = RESET = inverter on = pin high = IN_INV_STATE clear |
| S1 | host-tested (current with all open, both signs; OC flag) | :136, :141 | shunt scale and SH_OC polarity unknown (bench) |
| R1 | host-tested + mutants | :137-139 | |
| I1r | host-tested + mutants | "I1r:" block | the pins become GPOs first, then REG2 off, 100 ms, pulse, REG2 on: no CONFIG_UPDATE while REG2 is off |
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

## Wi-Fi/HTTP and the lid button (2026-12-02, second pass)

Nothing here has run on hardware. Portable parts are host-tested; the ESP glue only builds.

### What was added
| Item | Where | Tested |
|---|---|---|
| `/status` body: `state` (pass / incomplete / fault, from `st_indicate`), `first` (first failed or untested ID), `uptime_s`, `runs`, `shown` (fault on show after a short press), `ap_default_password`, then `report` = the existing `st_json` (fault, latched, override, every ID as `[pass/fail/not_tested, value]`) | `st_web.c` `st_status_json` | host: content, truncation, all three states |
| `/log` body: NVS entries oldest first, `{"seq","t_s","code","v":[4]}`; unknown codes print `"?"`; `E_NONE` is a "dealt with" entry (`core/pc_last.h`) | `st_web.c` `st_log_json` | host: exact text, truncation, a full worst-case log fits the 4096 B buffer |
| `/selftest` guard: refused unless nothing is commanded (GV14, precharge, charge relay), GV14_EN readback low, X2 high and the relay node high. HTTP answers 202 or 409 with the reason; `main.c` runs the test in its own task and **checks the guard again** just before `st_boot` | `st_web.c` `st_selftest_allowed`; `esp/main/main.c` | host: each refusal reason |
| Lid button state machine (debounce, classes on release, wake press ignored, stuck lead ignored) | `st_button.c` | host: 12 timing cases incl. bounce and clock wrap |
| Short press: last fault (latched, else newest log entry) for 5 s | `st_btn_fault`; `main.c` | host (selection); display only on console and `/status` |
| Long press that started with the fault latched: `st_clear_checked` (E_BQ needs every cell ≥ 3.00 V), then the full self-test again, same guard as `/selftest` | `main.c` | parts host-tested; the wiring is not |
| Off (held 10-30 s, acts on release): everything off, then `bq_shutdown` (RST_SHUT > 1 s) | `main.c` | not tested (needs bench I6) |
| Soft-AP WPA2, SSID/password/channel from menuconfig (`esp/main/Kconfig.projbuild`), `esp_http_server` on 192.168.4.1; started **after** the boot test; any Wi-Fi error is printed and the BMS runs on without it; Wi-Fi kept out of NVS (`nvs_enable = 0`); no internet calls | `esp/main/web.c` | builds only |
| Button GPIO: pressed = low. Netlist 2026-12-02: J208.1 (BTN_IN) to J208.2 GND; BTN_IN → R418 1 k → TS2_WAKE (U401.22); D404 BAS116 anode on BUTTON (GPIO12), cathode on TS2_WAKE; R419 100 k to +3V3. Pressed ≈ 0.5-0.6 V < V_IL 0.825 V (phase3 review row 9, esd.md) | `hal_esp.c` `hal_button` | polarity from the schematic, not the board |

With the core off (the default build) no HTTP route or button event can close anything (core on: `../spec/web-control.md`): the only gate to GV14_EN is still `st_close_allowed`, and this build never calls `set(..., true)` outside the self-test pulses. ADC inputs are all on ADC1 (GPIO1-10), so Wi-Fi doesn't block them (ADC2 is shared with Wi-Fi on the S3).

### Button timings (spec gives none: defaults, all ⚠️ to confirm with Chris)
| Press | Held | Action |
|---|---|---|
| ignored | < 30 ms | debounce |
| any | from 30 ms, while still down | core on and closing or closed: open at once, whatever the length (../spec/web-control.md rule 6). The rows below act on release |
| short | 30 ms - 1.5 s | ready: close, after 1 s with the pack not active and the button up and untouched; in a fault: show the last fault 5 s (FW-2 B; spec 6) |
| none | 1.5 - 3 s | gap, so a press is never taken as the wrong class |
| long | 3 - 10 s | in a fault that was there when the press started: clear it + re-run the self-test (spec 1.5); otherwise nothing more |
| off | 10 - 30 s | FW-2 B: open the contactor first, then BQ SHUTDOWN once the core is idle (`st_off_step`; dropped, pack stays on, if not open within 12 s; no close press accepted meanwhile). On release so a held button can't re-wake the BQ through TS2 |
| ignored | > 30 s | stuck button or shorted lead |
The press that woke the board is ignored until released.

### Secrets
`sdkconfig.defaults` carries the placeholder password `CHANGE-ME-bms-pw` ⚠️. Set the real one locally (`pio run -t menuconfig`, or edit the generated `sdkconfig.bms`, which is not in git); the firmware prints a warning at boot and `/status` reports `"ap_default_password":true` while the placeholder is in use. `POST /selftest` and `POST /api/ota` need header `X-BMS-Token` (CONFIG_BMS_OTA_TOKEN, 16–64 characters; the placeholder disables both). 5 wrong tokens lock both for 60 s; a request with no header is refused without counting (web/api.md).

### Counts
`make && ./test_host`: **184 checks, 0 failures** (was 167; FW-2 B off sequence +17). `python3 mutate.py`: **119 mutants** (2026-12-16: +9 for the FW-2 B off sequence, all killed; the stale 2 V LOAD+ mutant re-pointed to the 1 V P3 and weld thresholds, both killed); the same 4 old survivors.

### Open
- ✓ Button meanings settled by Chris, FW-2 2026-12-03 "Decision: B" (wake, then press again). No override on the button. intent.md J8 (pcb) and v14 notes §9a (main-battery) updated to match.
- LED code set (spec 7) still open: the short-press fault is shown on the console and in `/status`, not on the LED board.
- USB console JSON once per second on request: not done.
- Off: SHUTDOWN behaviour (REG1 drop, ESP32 brown-out) and whether TS2 re-wakes on release need bench I6.
- Not run: Wi-Fi coexistence with the RMT pulses and SPI timing; a self-test requested over HTTP runs the full `st_boot` (incl. P3, which charges LOAD+), with the radio on, unlike the first boot.

## 2026-12-03: K1101 not fitted (PCB-19)
- Rev C boards ship without K1101 (Chris hand-fits it). New option `CONFIG_BMS_K1101_FITTED` (esp/main/Kconfig.projbuild, default off): when off, `hal_esp` passes no inverter command, so check V1 stays not_tested and nothing latches (independent review B1: with the relay missing, V1 would latch E_INV and block the contactor). Turn it on after fitting K1101.
- Host test "K1101 absent must leave V1 untested and close allowed": 168 checks, 0 failures. ESP32 build (PlatformIO, Python 3.12, src/ layout as in the README) SUCCESS with the option off.

**2026-12-17:** B2 cell-NTC spread (pcb rule, selftest-spec B2 note): the 5 cell NTCs (BQ TS1, TS3, DFETOFF, ESP NTC4, NTC5) after their own range checks, in °C via core/pc_temp.c. Over 10 K warns (`/status` `ntc_spread_k`, dashboard warning), over 20 K fails B2 (E_RANGE). `make && ./test_host`: **190 checks, 0 failures**. `python3 mutate.py`: **163 mutants**, the same 4 survive (4 new for the spread, all killed). Review 1 (MAJOR): a channel inside the 0.1–3.2 V window that pc_temp can't convert (a shorted BQ NTC reads ~99 °C, an open ESP one ~3.1 V) now fails B2 instead of dropping out of the spread. The test fixtures now give BQ channels in the HAL's 0.1 K − 2231 form (pack_sim too, which also maps NTC5 to a cell, not the board).
