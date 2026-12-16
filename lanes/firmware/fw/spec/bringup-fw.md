# Bring-up firmware: a console build for bringup.md steps 3–21 (draft 1, 2026-12-16)

Plan phase 9: "one build per step, RAM trial before any OTP write, OTP writer gated behind a build flag". Instead of one image per step, a single **bring-up build** (`CONFIG_BMS_BRINGUP=y`, never the pack build) takes typed commands on the USB-JTAG console. The step order and pass values are pcb's (`lanes/pcb/bms/design/bringup.md`, draft 2026-11-30); this file only says what the firmware does for each step and what it refuses.

## Rules the console enforces
1. **Every output starts low and returns low.** Boot drives GV14_EN, CHG_RLY_EN, PRE_EN1, the pump, INV and LED_EN low before the console opens (step 4).
2. **Every output command is timed.** No output stays on past its cap; the console drops it on its own:
   | Output | Cap | Why |
   |---|---|---|
   | PRE_EN1 + pump (Q901) | 500 ms, then 10 s off before the next | R911 is 21 W if driven steadily (bringup 14); runtime-safety R911 budget |
   | GV14_EN | 5 s | 12 Ω test load is 12 W; long enough to read DDSG gating (step 15) |
   | CHG_RLY_EN | 5 s | 91 Ω load (step 16) |
   | INV pulse | 20–50 ms per pulse | bringup 17 |
   | LED_EN | 10 s | 1 A test resistor (step 18) |
3. **One output at a time**, except the pairs a step names (step 15: GV14_EN with DDSG; step 11: GV14_EN or CHG_RLY_EN with REG2 changes).
4. **Not with cells.** Output, REG2 and OTP commands are refused when the BQ reads any cell above 3.7 V or a stack above 14.0 V ⚠️ (a pack on J1 instead of the 1 kΩ simulator), and whenever ALERT is low.
5. **OTP write only in a separate build** (`CONFIG_BMS_BRINGUP_OTP=y`), and only after, in the same power-up:
   - the device number read 0x7695 ⚠️ (step 7),
   - a RAM trial wrote and read back every row of bq76952.md §7.3 (step 8),
   - the operator types `otp write 9236` (the REG0/REG12 address, so it can't be typed by habit),
   - B+ reads 10.0–12.0 V and every "cell" ≤ 0.5 V (cells disconnected, §7.1),
   - `OTP_WR_CHECK` byte 0 = 0x80.
   Any miss: refused with the reason. The write is irreversible (OTP bits only go 0 → 1).
6. **Nothing runs on its own.** No command repeats, no auto-close, no Wi-Fi (radio off in this build).

## Commands, by bringup.md step
| Step | Command | Firmware does | Prints |
|---|---|---|---|
| 3 | (boot) | IDF hello, build id, reset reason | `bringup <git id> reset=<why>` |
| 4 | `in` | read SH, ALERT, button, GPIO33/40/42, every sense input; outputs held low | each level |
| 6 | `adc` | REG1-side ADC reads: PACK, LOAD+, AC_SENSE, NTC4/5, TH1301 | mV each |
| 7 | `bq id` | blind MISO_REG1 = 0x60, SWAP_TO_SPI 0x7C35, read device number, CRC error count | number, CRC errors |
| 8 | `bq ram` | CONFIG_UPDATE, write §7.3 rows in order (Vcell Mode first), read each back, exit | row by row: wrote / read / ok |
| 8 | `bq st` | Safety Status A/B/C, Alarm Status, FET status (DDSG, DCHG) | flags |
| 9 | `otp check` / `otp write 9236` | rule 5 | each gate, then result |
| 9a | `bq reg2wrong` | write 0x0D to 0x9236 in RAM only, then run the boot test | expected `E_OTP_REG2` |
| 11, 11b | `reg2 on` / `reg2 off`; `out gv14` / `out rly` | REG2 via 0x0098; output on for its cap | input levels during |
| 12 | `ntc` | TH1301, NTC4, NTC5, BQ TS1/TS3/DFETOFF | mV and °C |
| 13 | `test` | the full boot self-test (selftest.c, unchanged) | the JSON report |
| 14 | `pre` | one precharge pulse burst ≤ 500 ms, LOAD+ sampled every 10 ms | LOAD+ curve |
| 15 | `out gv14` | as above, DDSG read before and during | levels |
| 16 | `out rly`; `ac` | relay on for its cap; AC_SENSE | levels, mV |
| 17 | `inv <n>` | n set/reset pulse pairs, INV_STATE checked each time | mismatches |
| 18 | `led on` / `led off` | LED_EN for its cap, FLT read | FLT level |
| 19 | `shunt` | 20 frames | current, OC flag |
| 20 | `imd` | IMD ADC only (r0 store is a later step) | mV |
| 21 | `off` | BQ SHUTDOWN | (board goes dark) |

Steps 0–2, 5, 10, 22 and 23 need no firmware command (meter, scope or the pack build).

## Portable part (host-tested)
`selftest/st_bringup.{h,c}`: command parsing, the cap table, rule 3 (one output), rule 4 (cell/stack/ALERT refusal) and rule 5's gate sequence as a pure state machine. The ESP glue (`esp/main/bringup.c`) only calls the HAL. Host tests check every refusal and every cap; mutants as for the rest of selftest.

## Open
- ⚠️ 0x7695 device number and the 14.0 V / 3.7 V "cells fitted" thresholds: pcb to confirm.
- ⚠️ Whether pcb wants one command per step (this) or scripted step runs that print pass/fail against bringup.md's numbers. Draft 1 prints values; the operator judges.
