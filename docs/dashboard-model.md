# Minimal pack picture for the web dashboard: parts, sensors and current path
For firmware (24 Dec 2026). Units mm, CAD frame: +x front, +y the charger side, +z up, module centred at x = 0, body bottom at z = 0. Positions are part centres read from the v17 STLs, sizes are x × y × z. Taps and thermistors: `cad/tower17.py tap_pts`, `lanes/pcb/flex/flex.kicad_pcb`, `lanes/pcb/bms/hw/bms.kicad_pcb`.

## Parts for a recognisable minimal pack (STL names)
| Part | STL | Centre | Size |
|---|---|---|---|
| Cells | `cell_1` … `cell_8` | x −126.7, −90.1, −53.5, −16.9, 19.7, 56.3, 92.9, 129.5; y 0; z 93.8 | 36.3 × 130.3 × 200.5 each |
| Series bars | `bus_A`, `bus_B`, `bus_C` | (−71.8, 33.5, 195.6), (1.4, −33.5, 195.6), (74.6, 33.5, 195.6) | 134.8 × 25 × 3.2 |
| Pack bar − | `bus_pack_neg` | (−110.8, −46, 223.5) | 66 × 50 × 59 |
| Pack bar + | `bus_pack_pos` | (110.5, −19, 223.5) | 60 × 54 × 59 |
| Main fuse, 250 A | `bs5191_fuse_0_body` | (123, 32.4, 272.1) | 28 × 23 × 14 |
| Service link | `strap_main` | (132.8, 12.1, 268.2) | 38 × 58 × 31 |
| Bar into the contactor | `bus_mod_in` | (139, −20, 251.4) | 26 × 52 × 3 |
| Contactor | `contactor_gv141bax` | (125.3, −47.4, 272.4) | 61 × 61 × 73 |
| + rail | `bus_mod_pos` | (49, −47.8, 251.4) | 151 × 38 × 3 |
| Inverter fuse 50 A, charger fuse 30 A | `bs2151_fuse_0_body`, `bs2151_fuse_1_body` | (45.2, −47, 272.1), (71.4, −47, 272.1) | 23 × 28 × 14 |
| − rail | `bus_mod_neg` | (−65.2, −56, 251.4) | 54 × 34 × 3 |
| Shunt (current sensor) | `shunt_bar`, `shunt_pcb` | (−107.2, −59, 254.6) | 84 × 35 × 3 |
| Main connector SB175 | `sb175_housing` | (−32, −47, 302.5), mating face up at z ≈ 342 | 56 × 25 × 79 |
| Charger | `charger_npb360` | (−30.6, 31, 246.1) | 183 × 96 × 49 |
| Charger relay | `relay_body` | (−132, 22.5, 293.3) | 26 × 25 × 26 |
| Inverter | `inverter_nts400p` | (7, 28.8, 296.3) | 186 × 101 × 34 |
| BMS board | `bms_pcb` | (1.7, 12.5, 322.1) | 213 × 65 × 1.6 |
| LED board | `ledboard_f` | (166.7, 0, 168.4) | 1.6 × 160 × 265 |
| Mains inlet, outlet | `panel_inlet_iec_c14`, `panel_outlet_nema515` | (146.7, 9, 321.4), (147.5, 50, 333.5), both in the lid | 23 × 48 × 37, 28 × 28 × 24 |
| Fan | `fan_8015` | (−158.2, 0, 270) | 15 × 80 × 80 |
| Outline | `body_half_A`, `body_half_B`, `lid`, `plate_front`, `plate_rear` | whole pack x −169…179, y ±95, z about −29…391 | a plain box is enough |

## Sensors
| Point | Position (x, y); z ≈ 197, on top of the busbar | Where |
|---|---|---|
| Voltage tap T1 (CELL0, pack −) | −108.94, −26 | `bus_pack_neg`, between cells 1 and 2 |
| T2 (CELL1) | −72.16, 26 | `bus_A`, cells 2 and 3 |
| T3 (CELL2) | 1.40, −26 | `bus_B`, cells 4 and 5 |
| T4 (CELL3) | 74.96, 26 | `bus_C`, cells 6 and 7 |
| T5 (CELL4, pack + before the main fuse) | 111.74, −31 | `bus_pack_pos`, cells 7 and 8 |
| FLEX_NTC1 | −115.9, −26 | above cell 1 |
| FLEX_NTC2 | −78.9, 26 | above cell 2 |
| FLEX_NTC3 | −5.0, −26 | above cell 4 |
| FLEX_NTC4 | 68.9, 26 | above cell 6 |
| FLEX_NTC5 | 118.7, −31 | above cell 8 |
| TH1301 (box air) | −17, 38.5, z ≈ 323 | top of the BMS board |

- 4S2P: the parallel pairs are cells 1 and 2, 3 and 4, 5 and 6, 7 and 8, counted from the rear. Pair n lies between CELL(n−1) and CELL(n). The BQ measures four pair voltages, never single cells.
- The thermistors sit on the flex beside each tap, so they read busbar and pole temperature near that cell, not the middle of a cell. Positions ±0.5 mm: the flex is placed by its slots.
- ⚠️ Which of Chris's labelled cells (C00 to C07) goes in which place is not fixed until the build.

## Main current path when discharging
1. Pack + of cells 7 and 8, `bus_pack_pos`
2. main fuse 250 A (MRBF in the Blue Sea 5191)
3. service link `strap_main`, then `bus_mod_in`
4. contactor GV141BAX
5. + rail `bus_mod_pos`, which feeds the SB175 +, and through the 2151 block the 50 A inverter fuse and the 30 A charger fuse (then the charger relay)
6. loads
7. back to the − rail `bus_mod_neg` (SB175 −, one inverter wire); the charger − and the other inverter wire land on the shunt's load stud, node B (−80.5, −59)
8. shunt, from node B to node A (−134, −59)
9. `bus_pack_neg`, pack − of cells 1 and 2

Charging runs the same path backwards.

- **One current sensor:** the shunt reads the net pack current. Inverter, charger and SB175 currents are not measured separately, so a split between them is an estimate.
- **Inverter plugged in or not:** no sensor reports that. The BMS only switches the inverter's remote input (CN301). Show "inverter on" from that command, and don't show it as measured.
