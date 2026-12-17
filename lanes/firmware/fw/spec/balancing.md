# Cell balancing (plan phase 4), draft 1, 2026-12-17

The pack is 4S2P LFP (LF105). The BQ76952 bleeds about 50 mA from one cell group through its internal switch and 2 × 20 Ω. The host decides which cells, once a second. Autonomous balancing is off in OTP (`Balancing Configuration` = 0x00). Source: pcb's `lanes/pcb/bms/design/parts/bq76952.md` §3.

## What 50 mA can do
50 mA on a 210 Ah group is 0.024 % of capacity per hour, so about 1 % (2 Ah) takes about 40 h of balancing. That evens out the small drift of matched cells over many charges. It is not a repair tool for a weak group. A group that keeps drifting is a fault to find on the bench.

## Rules (core/pc_bal.c, host-tested in sim/test_bal.c)
| Rule | Value | Why |
|---|---|---|
| At most 2 cells at once, never two adjacent | hardware | BQ heat (about 0.17 W typical for 2 cells, 11 K); the TRM balances only non-adjacent cells; cells 3 and 4 share node VC3 (pcb: "never 3 and 16 together") |
| Only above the LFP knee | start ≥ 3.40 V highest cell, keep going down to 3.38 V ⚠️ | below the knee an LFP cell's voltage says little about its SOC, so balancing there would chase noise |
| Which cells | ≥ 15 mV above the lowest to start, stop within 5 mV ⚠️ | hysteresis, so a cell doesn't toggle every second |
| Highest first | if more than 2 qualify, take the highest, then the next highest that isn't adjacent to it | |
| When | charging or at rest; never under a discharge above 5 A | IR drop under load hides the real spread |
| Not when hot | any cell NTC ≥ 45 °C ⚠️, board ≥ 55 °C ⚠️, or any NTC bad | the bleed heats the BQ; a missing temperature means no balancing |
| Not when faulted | pack FAULT, no BQ sample, a cell reading ≤ 0 or above 4.0 V | |

## Wiring (core build only, esp/main/main.c core_tick and hal_esp.c; not run on hardware)
- **Command (pcb fact check 2026-12-17, TRM SLUUBY2B p. 13, 85, 175):**
  - Subcommand `CB_ACTIVE_CELLS` 0x0083: mask little-endian at 0x40/0x41, then checksum and length 6. It works SEALED.
  - Cell n = bit n−1. Our cell 4 is on VC16, so it is bit 15 ⚠️ (bench: write 0x8000, read it back, and check CBSTATUS3).
  - Cell Balance Max Cells applies only to autonomous balancing, so host masks ignore it.
- **Timing:**
  - The policy runs once a second in the READY and CLOSED states, never during precharge, closing or opening.
  - While on, the mask is re-sent every second. Each write restarts the BQ's Cell Balance Interval (20 s default), so if the ESP stops, balancing stops within 20 s.
  - A 0 is written when balancing ends, and at once on any output change, which also holds balancing off for that second.
- **The BQ stops by itself**, without telling us, on CONFIG_UPDATE, a Protections A alert or fault (except COV), PF, DEEPSLEEP and SHUTDOWN. It also stops above its own Max Internal Temp of 70 °C, and outside Min/Max Cell Temp (−20/60 °C, BQ thermistors).
- **What the page shows:** the firmware reads 0x0083 back every second. `/api/live` `"balancing"` shows what the BQ reports, not what the firmware asked for.
- **Off conditions on top of pc_bal:** no shunt reading, an unread ALERT, any BQ status bit, or a self-test latch.
- **Heat (pcb):** 2 cells at a 55 °C board gives about 66 °C die typical, 81 °C at the bound. The BQ cuts out at 70 °C internal, under the 85 °C TOPR. ⚠️ 66 °C/W is JEDEC θJA: log the die temperature on the first balance run.
- **Reading offset:** VC16 draws about 35 µA per balanced cell (p. 87), so cell 4 reads slightly low while balancing. The 5 mV hysteresis is expected to absorb this and the IR drop ⚠️ (bench).
- **Optional, decided at bring-up:** Power Config CB_LOOP_SLOW (0x28A2) slows the scan while balancing, which raises the average current. The OTP table is unchanged.

## Open ⚠️
- Thresholds (3.40 / 3.38 V, 15 / 5 mV, 45 / 55 °C) are first guesses, to be set from bench data.
- Bench: the cell-4 bit, the die temperature on the first run, and whether a self-test rerun while balancing sees the bleed drop.
- Fresh review before the HAL drives it.
