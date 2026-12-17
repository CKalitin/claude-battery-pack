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

## Wiring into the firmware (not done yet)
- **Command:** host balancing through the BQ subcommand `CB_ACTIVE_CELLS` with a 16-bit cell mask. Cell 4 sits on VC16, so cell n = bit 0, 1, 2 and 15 ⚠️. pcb is asked to confirm the subcommand, the bit mapping and any built-in timeout before the HAL drives it.
- Re-sent every second with the new mask, and mask 0 on FAULT, sleep and any output change.
- `/api/live` `"balancing"` (today always false) shows the real mask.
- **Measurement:** while a cell bleeds, its reading drops by about 50 mA × the cell path resistance. The policy uses the readings as they are. With 5 mV hysteresis this is expected to be harmless ⚠️ (bench check).

## Open ⚠️
- Thresholds (3.40 / 3.38 V, 15 / 5 mV, 45 / 55 °C) are first guesses, to be set from bench data.
- pcb fact check: the subcommand, the bit mapping, the timeout, and whether 2 non-adjacent cells are fine for heat at 55 °C board.
- Fresh review before the HAL drives it.
