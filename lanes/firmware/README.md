# Firmware lane: map of what exists (2026-12-03, status refreshed 2026-12-17)

Owner: **firmware** agent (Chris, 2026-12-03: owns all firmware, safety-critical firmware included, plus the software and web GUI).
- `fw/`: ESP32-S3 firmware (moved from `lanes/pcb/bms/fw` on 2026-12-03, agreed with pcb).
- `web/`: telemetry dashboard and host-side tools (empty so far).
- Hardware facts (pins, BQ76952 OTP, drivers, IMD, LED link) belong to **pcb**: firmware asks, never guesses.
- Plan: issue FW-1 (`plan.md`). Decisions: `decisions.md`. Status: `STATUS.md`.

**Nothing below has run on hardware.** "Tested" means the host model (`fw/selftest/test_host.c`) and the mutation run, and both were written from the same spec as the code. Re-checked 2026-12-03: `make && ./test_host` gives 168 checks, 0 failures.

## 0. Status on 2026-12-17 (sections 2a–4 below are the 2026-12-03 map, kept for history)
**There is now firmware that runs the pack, in a bench-only build.** The safety core closes the contactor only with `CONFIG_BMS_CORE_BENCH`. The default build still closes nothing. **None of it has run on hardware:** every row below is host-tested and builds clean (ESP-IDF 5.5, -Werror). The bench is the next gate.

| Area | Where | Checks | Review |
|---|---|---|---|
| Boot self-test (selftest-spec rev B), fault log, web `/status` `/log` | `selftest/` | test_host 184 | yes |
| Runtime safety core: states, close sequence, cell and current limits, ALERT, faults, charge control | `core/pack_core.c`, spec/runtime-safety.md | test_core 280, whole-pack sim 79, fuzz | several passes |
| Task watchdog (R4), 1 s, panic → reset → outputs low | `esp/main` | build only | pending |
| SOC (coulomb count with OCV anchors) | `core/pc_soc.c` | test_soc 17 | yes |
| Balancing (≤ 2 non-adjacent cells, read-back) | `core/pc_bal.c`, spec/balancing.md | test_bal 23 | yes, pcb fact check |
| Per-group resistance (open cell in a pair: warning) | `core/pc_res.c`, spec/group-resistance.md | test_res 11 | self-check |
| Energy record (Wh, Ah, cycles in NVS) | `core/pc_ledger.c` | test_ledger 11 | self-check |
| Calibration store (shunt, 3V3 rail, box air; IMD pending) | `selftest/st_cal.c`, `esp/main/cal_nvs.c` | test_cal 28 | 2 passes |
| NTC conversion with the measured rail | `core/pc_temp.c` | test_temp 21 | yes |
| Telemetry `/api/live`, `/api/history`, dashboard | `core/pc_live.c`, `core/pc_hist.c`, `web/` | test_live 19 | yes (look: FW-3) |
| LED display with the 1 A / 2 A power cap | `core/pc_led.c` | test_led 42, test_led_map | yes |
| OTA with rollback and signed images; token with lockout | `selftest/st_ota.c`, `esp/main/web.c` | test_ota 47 | 2 passes |
| Bring-up console (bringup.md steps 3–21, OTP gated) | `selftest/st_bringup.c`, `esp/main/bringup.c` | test_bringup 94 | yes |

**Still open:**
- **Chris:** FW-4, the auto-off time. The idle timer and sleep are built after his answer.
- **Bench:** IMD r0 (alarm off until then), the shunt offset and gain, the 3V3 rail, the cell-4 balancing bit, the watchdog checks, the LED orientation, OTA rejection of wrong-key images, precharge timing.
- **Bench data:** SOH (measured capacity) and the open-cell thresholds.

## 1. The board the firmware runs on
- BMS rev C. Gerbers are rev B copper with the layout A connector move. Cart only, not ordered.
- ESP32-S3-WROOM-1U-N8: 8 MB flash, no PSRAM, Wi-Fi with a U.FL antenna.
- BQ7695204 AFE on SPI with CRC. Tesla shunt on SPI through a TXU0304, 5 V.
- Rev C ships with **K1101 not fitted** (the inverter latching relay). Chris hand-fits it. Firmware flag `CONFIG_BMS_K1101_FITTED`, default off.

| Function | Hardware | Firmware's part | Hardware doc (pcb) |
|---|---|---|---|
| Contactor GV14 | 2 low-side FETs in series: GPIO41 GV14_EN **AND** BQ DDSG | close and open decisions; X2 sense | parts/gv14-driver.md |
| Precharge | 2 P-FETs: PRE_EN1 (GPIO46) + AC-coupled PRE_PUMP (GPIO44). Hardware limit ≤ 1 s | sequence; "done" = BQ PACK ≥ B+ − 1 V | parts/precharge-fets.md |
| Charger relay | GPIO47 CHG_RLY_EN **AND** BQ DCHG | charge on/off, thermostat, full | parts/charger-relay-driver.md |
| Inverter remote | latching relay K1101, SET GPIO21, RESET GPIO48, state on GPIO13 | inverter off at 2.75 V/cell | parts/inverter-remote.md |
| Cells, NTCs | BQ (4 cells, TS1, TS3, DFETOFF) + ESP ADC1 (NTC4, NTC5, board NTC) | limits, balancing, SOC | parts/bq76952.md, ntc.md |
| Current | Tesla shunt SPI frames + OC flag (GPIO14) | coulomb count, current limits | docs/tesla-shunt.md, parts/shunt-spi-translator.md |
| IMD | divider to GPIO1, r0 0.3125 nominal | insulation alarm after calibration | ad-dividers.md, bench 10/10a |
| AC present | divider to GPIO9 | charger logic | interface §2 |
| LED board | eFuse LED_EN GPIO45, FLT GPIO39, data GPIO43 (RMT); REV C: 617 SK6805-EC20 (21 in the top row, 596 matrix) | SOC display; **5 W typical / 10 W peak cap** | parts/led-link.md, lanes/pcb/led/design |
| Button | GPIO12 (wakes the BQ through TS2) | short / long / off presses | intent.md §3 J8 |
| Wake / off | BQ_RST_SHUT GPIO16: held high ≥ 1 s = SHUTDOWN | sleep, UV latch | bench-checks I6 |

Pins: `lanes/pcb/bms/design/parts/esp32-pinmap.md`. The fw README audited all 29 GPIOs against the netlist on 2026-12-02 and found them matching.

## 2. What exists

### 2a. Code in `fw/` (C99 and ESP-IDF 5.5; about 850 lines of code, 1,080 with the host test)
| Part | Files | State |
|---|---|---|
| Boot self-test (selftest-spec rev B: B0-B2, G0-G4, C0-C4, P1-P4, L1, P4L, V1, I1r, R1, S1, M1, M2) | `selftest/selftest.[ch]` | **host-tested**: 195 checks, 163 mutants, 1 survives (equivalent: a pulse error is -1, which has every bit set) |
| Close pre-condition check `st_close_allowed()` (a yes/no check; GV14_EN itself is written by the self-test pulses and the HAL's `h_set`/RMT) | selftest.c, hal_esp.c | host-tested. **No code path ever holds the contactor closed for use** |
| Brown-out counter, pin polarity, two-range NTC ADC | `selftest/st_boot_aux.c` | host-tested |
| Fault log, 32 entries in NVS | `selftest/st_log.c`, `esp/main/log_nvs.c` | logic host-tested; NVS untested |
| SPI error rate (> 1 % over 10 s) | `selftest/st_rate.c` | host-tested |
| Lid button state machine (short / long / off bands) | `selftest/st_button.c` | host-tested; the bands are defaults Chris hasn't confirmed ⚠️ |
| `/status`, `/log`, `POST /selftest` JSON + guard (token and 5-wrong lockout since 2026-12-17, shared with OTA) | `selftest/st_web.c`, `esp/main/web.c` | JSON host-tested; HTTP and soft-AP only build |
| Shunt frame parser | `selftest/shunt_proto.c` | from Chris's shunt repo; scale uncalibrated ⚠️ |
| ESP32 HAL for the rev B pins | `esp/main/hal_esp.c` | builds with -Werror; never run |
| BQ OTP table (42 registers) | `esp/main/otp_table.h`, made by `esp/gen_otp.py` from bq76952.md §7.3 | generated; **no OTP write code exists**, and none should run without the bench procedure |
| Main loop | `esp/main/main.c` | boot test, 1 Hz checks, button, web. Never closes |

Build: PlatformIO 6, espressif32 6.13, ESP-IDF 5.5, **Python 3.12** (`~/.venvs/pio312/bin/pio`). Copy `selftest/*.[ch]` except `test_host.c` next to the sources, use a `src/` layout with a top `CMakeLists.txt` (`project(st)`), and run it through `heavy-run`. Last build 2026-12-03: SUCCESS.

### 2b. Specs and docs the firmware must follow (pcb's or main-battery's; read, don't edit)
| Doc | What it gives firmware |
|---|---|
| `lanes/pcb/bms/design/selftest-spec.md` rev B | boot and run checks, reactions (E_X2, E_WELD, E_BQ, E_SPI, E_OTP, E_PUMP), reporting |
| `lanes/pcb/bms/design/intent.md` | functions, safe states, wake and off, UV ladder, OTP mandatory (B9), USB rules |
| `lanes/pcb/bms/design/bringup.md`, `bench-checks.md` | bringup steps 3, 4, 7-9a, 13-21; bench-checks I1-I6 interlock checks and **bench-checks row 16: refuse to close with F202 open** |
| `lanes/pcb/bms/design/parts/esp32-pinmap.md`, `esp32-s3.md` | pins, straps, power-up glitches, ADC1 only with Wi-Fi |
| `lanes/pcb/bms/design/parts/bq76952.md` | OTP list §7.3, RAM trial §7.2 |
| `lanes/pcb/bms/design/parts/led-link.md`, `lanes/pcb/led/design/intent.md` | eFuse limit 2.58 A, 2 A firmware cap (written for 309 pixels; for the 617 of REV C see `led-power-617.md` there and `lanes/pcb/led/revc/fab-notes.md`) |
| `lanes/pcb/bms/design/decisions.md` | B8 (hardware charge stop), B9 (OTP), B10 (precharge time), B31 (button override) |
| `docs/telemetry-ideas.md` | dashboard wish list. Chris: **"extremely beautiful"**, dark theme, red accent |
| `docs/owner-requirements.md` | D37: **burst rating is a firmware rating** (500 A ≤ 30 s only at ≥ 30 % SOC and ≥ 10 °C) |
| `spec/interface.md` §1-2 | voltage window, charge CV 14.2 V, charge inhibit < 2 °C, UV ladder 2.90/2.80/2.75/2.60, charger relay rules |
| `docs/afe.md` | BQ's OCC/OCD/SCD are **off** (no SRP/SRN): over-current is fuses + firmware |
| `docs/signal-wiring.md` | a blown inverter fuse shows as "precharge never completes" |
| `docs/power-train.md` §9 | precharge 0.5 s time-out, one retry, R911 energy |
| `docs/v14-design-notes.md` §9a | UV latch, re-enable at min cell ≥ 3.00 V; per-group resistance for an open cell |
| `docs/tesla-shunt.md` | shunt sign from a known current |
| `docs/signal-wiring.md` T19, `docs/v16-decisions.md` D32/D43 | GV14 breaks A1→A2 only |
| `docs/converters.md`, `docs/cooling.md` | thermostat example 45 °C; option-D inverter power limit |
| `docs/control-board-electrical.md` | mostly superseded (8S / dual-mode era); historical only |

## 3. Stubs: code exists but the function doesn't work yet
| Stub | Effect today | Needs |
|---|---|---|
| ~~ALERT polled at 1 Hz, never cleared~~ **ALERT interrupt written 2026-12-03:** the ISR drops GV14_EN, CHG_RLY_EN and PRE_EN1; the main loop logs Alarm Status + Safety Status A/B/C, then clears the BQ latch (TRM 12.2.17). Builds; **not run on hardware, independent review pending** | the build still has no close path at all | review; bench (MSK_SFALERT nuisance?) |
| IMD (M2): no stored r0, ADC not read | check stays not_tested | calibration store; bench 10a |
| M1 60 Hz chassis check | not_tested | `on_charger` / AC sense wiring |
| ~~Inverter coil pulse uses a 30 ms task delay~~ **esp_timer one-shot since 2026-12-17:** the timer ends the 30 ms pulse, and a second pulse is refused while one runs | done (only built with K1101 fitted) | bench: scope the pulse |
| SH_OC polarity unknown | S1 OC flag meaning unknown | pcb / bench 11 |
| 3V3 check | always "ok" (rev B has no 3V3 ADC) | hardware: none on rev C |
| BQ device number and data-memory CRC | not checked | read once at bring-up, then pin it |
| ~~B2 NTC spread < 10 K~~ **done 2026-12-17 (pcb rule):** 5 cell NTCs, > 10 K warns, > 20 K fails B2 | done | bench: log the spread after full power and a full charge |
| LED code set (spec §7) | faults shown on console and `/status` only | LED-board protocol and font |
| Button bands | defaults | Chris (three meanings: intent "long = off", spec 1.5 "long = clear fault", B31 "held = precharge override") |
| Wi-Fi password | placeholder `CHANGE-ME-bms-pw` | real one in local `sdkconfig`, never in git |

## 4. Missing: no code and no spec
The boot self-test is all that exists. **There is no firmware that runs the pack.**

| # | Missing | Safety? | Notes |
|---|---|---|---|
| M1 | **Runtime safety spec** (draft 0 started: `fw/spec/runtime-safety.md`, unreviewed): state machine (SLEEP → BOOT_TEST → READY → PRECHARGE → CLOSED → FAULT), close and open rules, cell limits, fault table | **yes** | selftest-spec covers the boot test only |
| M2 | Contactor close sequence: precharge → LOAD+ check (incl. bench-checks row 16, open F202) → close → verify X2 and current | **yes** | B31 override. **Today's self-test fails bench-checks row 16:** P3 can't see an open F202 (the simulator shows LOAD+ full in 10 ms with F202 open) |
| M3 | Cell limits in firmware: 2.90 V off, 2.75 V inverter off, OV and temperature, charge inhibit < 2 °C, burst and continuous current per D37 (EVE Tables 12-13) | **yes** | ⚠️ how firmware limits current: it can only open the GV14 or turn the inverter off; the SB175 DC out has no other limiter |
| M4 | ALERT as an interrupt + BQ fault decode + latch and re-qualify | **yes** | stub above |
| M5 | Charger control: relay closes only with GV14 closed, AC present, T > 2 °C, not full, box air under the thermostat limit | **yes** | interface §2; thermostat limit not decided ⚠️ |
| M6 | Watchdogs: task WDT, BQ link loss → open both | **yes** | st_link exists for the BQ |
| M7 | OTP programming procedure (bench only, RAM trial first) | **yes** | bringup 7-10; B9 |
| M8 | SOC: coulomb count + OCV correction at the curve ends; SOH; energy ledger | no (feeds D37 limits) | needs shunt calibration |
| M9 | Balancing policy (BQ internal, about 50 mA) | low | |
| M10 | Sleep / auto-off: SHUTDOWN after idle; wake by button only (D33) | yes (UV latch) | ≤ 10 µA budget |
| M11 | LED display: SOC digits + fill bar, fault codes, power cap enforced in code | yes for the cap (eFuse 2.58 A backs it) | 617 pixels, idle 617 mA of the 1 A ⚠️, 2 A peak |
| M12 | Telemetry API (stable JSON, history ring buffer) | no | |
| M13 | **Web dashboard** in `web/`: "extremely beautiful", dark, red accent, served from flash | no | telemetry-ideas.md |
| M14 | OTA update with rollback; flash layout (two app slots + web assets) | yes (a bad image must not close anything) | 8 MB |
| M15 | Calibration store: IMD r0, shunt offset and gain, NTC | partly | |
| M16 | Whole-pack host simulator (cells, shunt, BQ, coils) to test M1-M6 off hardware | test tool | extends test_host |
| M17 | Independent review of each safety part before it is called done | process | Chris's review rule |

## 5. Open questions owned by others
- pcb: SH_OC polarity; REG2 divider to GPIO5 next rev; whether ALL_FETS_OFF drops DDSG (bench I5).
- main-battery: charge-pause thermostat limit (box air); whether D37 current limits need a hardware actuator beyond opening the GV14.
- Chris: button meanings and timings; SOC display style; dashboard look; (decided 2026-12-24: the website may close and clear faults, decisions.md D7, D8).
