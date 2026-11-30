# Request from pcb: BMS board with Mini-Fit Jr headers (supersedes the connector rows of pcb-bms-space-claim.md)

**Date:** 2026-11-29. **From:** pcb. **For:** main-battery (spec/interface.md §4, harnesses.md, tower17/harness17).
**Why:** Chris (2026-11-29): "mini fits for everything, debate increasing space with main battery agent". Agreed with main-battery the same night: board lowered 2 mm (1 mm standoffs, lid unchanged at z 333), envelope x −105…+80, y −20…+45. pcb decisions B13 (headers) and B14 (board size) in `lanes/pcb/bms/design/decisions.md`.

## What changes in spec §4
- **Size: 160 × 65 × 1.6 mm** (140 × 65 until 2026-11-30, agreed with main-battery; corners r 3), pack x −105…+55, y −20…+45. Board top z 317.1, underside 315.5. Mated Mini-Fit top z 330.9 (13.8 mm), 2.1 mm under the lid.
- **Headers: Molex Mini-Fit Jr 5569 right-angle, tin, with pegs**; cable side 5557 receptacles with **tin** crimps 39-00-0038 (18–24 AWG). Don't mix gold and tin.
- THT tails up to 2.76 mm below the board: relief slots in the G10 bridge at the rectangles below (main-battery's offer).
- J2 is a 2×4 for Chris's new 8-pin shunt harness (pin map: Chris 2026-11-30, mating face ✓).

## Pin maps (schematic sheet 2; Mini-Fit circuit numbers; row 1 = circuits 1…n/2)
| J | Header | Pins |
|---|---|---|
| J1 | Hirose FH12-12S-0.5SH(55) FPC, unchanged | 1 CELL4, 2 CELL3, 3 CELL2, 4 CELL1, 5 CELL0, 6 GND, 7–11 NTC1–5, 12 GND |
| J2 shunt | 0039300080 (2×4) | **Chris 2026-11-30:** 1 +5V (VDD), 2 open (PIN8 = STM8 PC4), 3 MISO, 4 SCK, 5 GND (VSS), 6 NSS, 7 MOSI, 8 OC (PIN7). Plug mating face, latch up: latch row 5 6 7 8, board-side row 1 2 3 4. Circuit numbering ✓ Molex 55690002-SD A2; mating-face view ✓ Chris 2026-11-30, via main-battery |
| J3 power | 0039300040 (2×2) | 1 B+, 2 LOAD+, 3 GND (node A), 4 CHASSIS |
| J4 GV14 | 0039300020 (2×1) | 1 X1 (B+), 2 X2 |
| J5 LED board | 0039300040 (2×2) | 1 5V switched, 2 DATA, 3 GND, 4 GND |
| J6 charger relay | **0039300060 (2×3)**, housing 39-01-2060 (2026-11-29: keyed against the J3 2×2, main-battery's mis-mate check) | 1 coil 86 (B+), 2 spare, 3 coil 85, 4 spare, 5 AC_SENSE, 6 spare |
| J7 inverter CN301 | 0039300020 (2×1) | 1, 2 dry contact (short = inverter off) |
| J8 lid button | 0039300020 (2×1) | 1 BTN, 2 GND |
| J9 box NTC | 0039300020 (2×1) | 1 NTC, 2 GND |
| J10 USB-C | GCT USB4105-GF-A (sheet 6, ref J601) | bench use, lid off |

## Placement (generated from the board by `lanes/pcb/bms/hw/gen/mech_report.py`)
Outline: 160 x 65 mm, pack x -105.0...55.0, y -20.0...45.0; board top z 317.1, underside 315.5 (1 mm standoffs on the G10 bridge, main-battery 2026-11-29).

Mounting holes (M3, unplated, 3.2 mm):
- H201: (-100.0, -15.0)
- H202: (50.0, -15.0)
- H203: (-100.0, 40.0)
- H204: (50.0, 40.0)

| Ref | To | Header | Courtyard x | Courtyard y | Mates toward |
|---|---|---|---|---|---|
| J201 | SENSE FLEX (cell taps + NTCs) | FH12-12S-0.5SH(55) | -105.0...-97.01 | 18.39...30.61 | -x |
| J202 | TESLA SHUNT 1016792-00-C (Chris's 8-pin harness) | 0039300080 | -105.0...-82.66 | -10.04...9.04 | -x |
| J203 | POWER TAPS + CHASSIS (B+, LOAD+, node A, IMD ring lug) | 0039300040 | -77.34...-66.66 | -20.0...2.34 | -y |
| J204 | GV14 CONTACTOR COIL | 0039300020 | 32.66...55.0 | 21.25...27.75 | +x |
| J205 | LED BOARD (front panel) | 0039300040 | 32.66...55.0 | -5.84...4.84 | +x |
| J206 | CHARGER RELAY + AC PRESENT | 0039300060 | -70.45...-55.55 | 22.66...45.0 | +y |
| J207 | INVERTER REMOTE (NTS-400P CN301) | 0039300020 | -48.25...-41.75 | 22.66...45.0 | +y |
| J208 | LID BUTTON | 0039300020 | -37.25...-30.75 | 22.66...45.0 | +y |
| J209 | BOX-AIR NTC (NTCLE413E2103F102L) | 0039300020 | -26.25...-19.75 | 22.66...45.0 | +y |
| J601 | J10: USB-C receptacle, USB 2.0, top mount, +y edge | USB4105-GF-A | -16.37...-5.63 | 35.97...45.0 | +y |

THT tail rectangles (all plated holes and pegs of each part, pack x/y; tails <= 2.76 mm below the board):

| Ref | x | y |
|---|---|---|
| J202 | -99.9...-82.7 | -8.8...7.8 |
| J203 | -76.0...-68.0 | -14.8...2.3 |
| J204 | 32.7...49.9 | 22.5...26.5 |
| J205 | 32.7...49.9 | -4.5...3.5 |
| J206 | -69.2...-56.8 | 22.7...39.9 |
| J207 | -47.0...-43.0 | 22.7...39.9 |
| J208 | -36.0...-32.0 | 22.7...39.9 |
| J209 | -25.0...-21.0 | 22.7...39.9 |
| J601 | -16.3...-5.7 | 36.1...43.2 |
| R911 | -14.2...12.1 | -13.3...-9.9 |
