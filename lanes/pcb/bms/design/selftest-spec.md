# Firmware self-test specification, rev B (draft 2026-11-30)

Replaces per-output LEDs (Chris, intent §8) and the status LED (removed, B28). Where the older text (parts/self-test.md) mentions SNS_PRE, USB_ST or Q801/Q802 roles, this file wins. ⚠️ = not bench-proven. Pins from parts/esp32-pinmap.md.

## 1. Rules
1. Nothing closes until the boot test passes; a failed or "not tested" step is never treated as a pass.
2. Tests run with the contactor open, no precharge, LOAD+ < 1 V where stated.
3. Pulses come from the RMT peripheral, 50 µs, read at 30 µs; never a software delay.
4. After driving DDSG or DCHG as GPO: restore 0xAA, read back; mismatch = latched fault.
5. A latched fault needs a button long-press or a command, and the fault stays in the log (NVS, 32 entries: time, code, 4 values).
6. **Interlock meaning: "ESP32 AND no fault"**, not two keys (bench-checks): the firmware must treat GPIO41, Q801, U801 faults as able to close the GV14, and react (section 5).

## 2. Checks, order, what each can and cannot show
| ID | When | Check | Pass | Finds | Cannot find |
|---|---|---|---|---|---|
| B0 | boot | reset cause, 3V3 (ADC), USB present, LED rail off | within limits | brown-out loop (3 in 60 s = latch) | |
| B1 | boot (the coil enables stay low until B1, B1a, B1b and G0-G4 have passed) | BQ: device number, CRC, every OTP register of bq76952.md 7.3 against a table, **REG12 Config = 0xFD** | all equal | wrong or lost OTP, REG2 off | REG2 actually 5 V: no ADC (I1) |
| B2 | boot | PACK, 4 cells, 3 BQ NTC, 2 ESP NTC, TH1301, AC_SENSE, IMD, shunt | in range and plausible (cells 2.5-3.65 V, NTC 0.1-3.2 V; cell-NTC spread: see B2 note) | open or shorted wires | an NTC that reads a plausible wrong value |
| B1a | boot, before any G or C step | **Wrong-OTP trap:** read 0x9236 from data memory. 0xFD = go on. **0x0D (REG2 off) = `E_OTP_REG2`: no test pulses, no close, say "BQ programmed before 2026-11-30: top up OTP to 0xFD".** Anything else = `E_OTP` | 0xFD | a board written with the old list | a REG2 that is enabled but not 5 V |
| B1b | boot, after B1a | **REG2 is proven by its effect:** G3 and C3 must pull X2 and the relay node low. With REG2 absent U802/U1002 are unpowered and both nodes stay high, so G3 and C3 fail together = `E_REG2` (a FET open on one path fails only its own) | both pass | REG2 missing, cut, or shorted low | exact voltage |
| G0 | boot | X2 (SNS_GV14) high with both off | high | open coil, both FETs shorted | |
| G1 | boot | pulse GV14_EN (Q801) only, DDSG low | X2 stays high | Q802 shorted | |
| G2 | boot | DDSG_HI only (Q802) | X2 stays high | Q801 shorted: `E_X2` if G0 and G1 passed (`E_GV14` until 29 Dec 2026); the pins stay GPOs, so an ESP32 restart then shows `E_OTP`: expected, and safe | |
| G3 | boot | DDSG high, wait 2 ms (a GPO command takes 500 µs, TRM Table 9-2; bench 31), then pulse GV14_EN | X2 low | shorted coil, a FET open | partial coil fault |
| G4 | +1 ms | X2 high again | high | open coil | |
| C0-C4 | boot | same five on the charger relay (SNS_RLY, CHG_RLY_EN, DCHG) | as tabled | as above | |
| P1 | boot, LOAD+ < 1 V | Q901 only, **300 ms** (was 10 ms: the BQ measures PACK only once per 3 loops, 189 ms, TRM 4.1.1, so a 10 ms step read the value from before it) | LOAD+ stays low | **Q902 shorted** | Q901 open (looks the same) |
| P2 | | pump only, 300 ms, burst re-armed every 40 ms | LOAD+ stays low | Q901 shorted | |
| P4 | | Q901 on, pump static high, 300 ms | LOAD+ stays low | AC coupling broken | needs P1 |
| P3 | | Q901 + pump 0.5 s, then both off and wait 300 ms | LOAD+ ≥ B+ − 1 V (PACK and stack are each ±0.5 V, so this is the margin) | open path | |
| L1 | boot and on change | LED_EN on: LED_FLT high after 10 ms (black frame sent first; the SK6805 pixels are dark at power-up by both datasheets ⚠️ bench) | as tabled | short, overcurrent | dead LED; **the LED rail being off: no pin reads it (the "off: rail low" step written before 2026-12-01 is not testable on rev B)** |
| P4L | boot, after L1 | P4 with LED frames streaming (GPIO43 data beside GPIO44 pump) | LOAD+ stays low | LED data coupling into the pump | |
| V1 | after each pulse | INV_STATE matches the last command within 50 ms | equal | stuck relay, driver | |
| S1 | 1 Hz, 200 ms after a command ⚠️ | shunt SPI frame and OC flag, current vs commanded state (e.g. charging with the relay "open") | consistent | **relay or contactor welded**, missing current | |
| R1 | 1 Hz | GV14_EN readback and SNS_GV14 state vs command | consistent | commanded-off but X2 low | |
| I1r | once per power cycle, before close | Order since 24 Dec 2026 (firmware's change, reviewed, ⚠️ not run on hardware): DDSG and DCHG to GPO and low; **then** BQ REG2 off (0x0098, value 0xED); wait 90 to 100 ms (30 to 40 until 29 Dec; about 14 calculated, not measured); pulse **GV14_EN and DDSG_HI together** with no CONFIG_UPDATE in between (it might switch REG2 back on, bench 29): X2 stays high; outputs low; REG2 on again; DDSG and DCHG restored to 0xAA and read back. (GV14_EN alone, as written before 2026-12-01, could not detect anything: Q802 is off either way. Found by fw/selftest.) | high | REG2-to-+5V bridge | a bridge too weak to run U802 ⚠️ bench |
| M1 | while charging | 60 Hz on IMD_ADC | present ⚠️ | open chassis lead | on battery only: no signal, report "unknown" |
| M2 | 10 s | IMD r within ± 0.02 of the stored r0 | yes | insulation fault | uncalibrated board: alarm disabled, says so |

**B2 cell-NTC spread (decided by pcb 2026-12-17, for firmware):**
- Sensors: the 5 cell NTCs only: BQ TS1, TS3, DFETOFF and ESP NTC4, NTC5. Not TH1301 (board, runs warm).
- Spread = max − min of those 5, computed only after each has passed its own 0.1-3.2 V open/short check.
- Spread > 10 K: warning only, shown on /status and the dashboard; the close goes ahead.
- Spread > 20 K: E_RANGE, a B2 fail, so no close. Re-checked at every boot, so it clears once the cells even out.
- Why 20 K: the NTCs sit on large LF105 cells, and normal heat from use or charging (the inverter side) spreads them by a few K, maybe ~10 K. More than 20 K means a sensor off its cell, a wrong part, or a really hot cell, and any of those should block the close.
- No "at rest" condition: the BQ's no-current time isn't known across a SHUTDOWN.
- ⚠️ Bench: log the 5-NTC spread after a full-power inverter run and after a full charge. Change the thresholds only if the measured spread comes within 5 K of them.

## 3. Not testable on the board (say so in the report)
Coil contact weld before the first close (only S1 and LOAD+ show it), **the REG2 voltage itself: nothing on rev B measures it.** main-battery asked that the coil stay off until REG2 measures 5 V: on rev B the board can only check the register (B1a) and the effect (B1b); 4.5-5.5 V is measured once by hand at bring-up (I1). Next rev: a 2-resistor divider from REG2 to the free GPIO5 (ADC1) would do it properly. The BQ's own comparators (a true OV/UV trip needs the bench), R911 health beyond P3, chassis lead on battery, both gate-source shorts at the same time.

## 4. Timing (budget at boot, contactor open)
B0-B2 < 600 ms (BQ read 100 ms after wake), G and C steps < 20 ms each with 100 ms coil rest, P steps about 1.5 s, total < 5 s before "ready". If LOAD+ > 1 V at boot: skip P1-P4, report "not tested", retry after 60 s; **never close the contactor on an untested precharge pair** unless Chris overrides with a held button (decided, B31).

## 5. Reactions
| Condition | Action | Reported as |
|---|---|---|
| any boot-test failure | no close, latched, LEDs show E-code, Wi-Fi/USB log | `E<ID>` + values |
| SNS_GV14 low with no command | REG2 off at once, whatever the current, read again after 40 ms (29 Dec 2026). High: `E_X2`. Still low: open coil or lead, `E_GV14`. RST_SHUT high > 1 s (BQ SHUTDOWN drops REG1 and REG2) only if `E_X2` stands and the coil is still on ⚠️ bench I6; log first | `E_X2` or `E_GV14` |
| Current over the idle limit with precharge, contactor and charger relay all commanded open. (Until 3 Dec 2026: LOAD+ ≥ B+ − 2 V after 60 s. Dropped, because nothing drains LOAD+ quickly, so a charged bus looked like a weld.) | open everything, latched | `E_WELD` |
| ALERT/XDSG/XCHG from the BQ | drop GV14_EN / CHG_RLY_EN at once, latched until re-qualified (cell min ≥ 3.00 V for UV) | `E_BQ` + safety status |
| OTP mismatch (B1) | no close; do not rewrite OTP from firmware | `E_OTP` |
| BQ silent: 3 failed CRC-checked reads in a row at 100 ms (about 0.3 s plus bus time) | open **both** relays at once, latched (st_link, review pass 8 G7) | `E_SPI` |
| any failed 1 Hz sample | open everything, latched | `E_SPI` |
| SPI CRC errors > 1 % over 10 s | drop GV14_EN, log | `E_SPI` |
| Reserved: PRE_PUMP while LED data runs (pins 36/37 adjacent) | run P4 with LED frames on, once per boot | `E_PUMP` |

## 6. Reporting
- **Wi-Fi/HTTP:** `/status` JSON (state, faults, last test with each ID: pass, fail, not_tested, value), `/log` (NVS entries), `/selftest` runs it on request with the contactor open.
- **USB console:** same JSON one line per second on request; boot prints one summary line.
- **LED board:** red "E" plus the ID number; amber = "not tested"; never green while anything is untested.
- **Button:** short press shows the last fault for 5 s.

## 7. Open (with whom)
LED code set (LED-board design); whether REG2 off/on once per power cycle is acceptable for the GV14 path (it opens the coil); times above are estimates.
