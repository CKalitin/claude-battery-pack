# Cell taps without a custom flex (Chris, 2026-12-01)

"If fuse necks and the bending aren't established, I want to derisk instead of ordering a flex PCB. Integrate fuses onto BMS board or another solution."

**Superseded the same day.** Chris: "No, I'm fine with flex, just so long as it's not high risk." main-battery: taps move 2.13 mm end to end after clamping, and the fan blocks a straight FFC unless J201 moves. Outcome: option C, flex with chip fuses, see ../flex/design.md §7.

*Original proposal:* **rigid FR4 tap board on the cells with a rated chip fuse beside each M3 screw, plus a catalog gold FFC to the unchanged J201.** ✓ = read by me on the maker's sheet, ⚠️ = open.

## Requirements
| # | Requirement | From |
|---|---|---|
| T1 | No fusible neck, every tap fuse a catalog part with a sheet covering the fault | Chris 2026-12-01 |
| T2 | Every bend inside a maker's published limit | Chris 2026-12-01 |
| T3 | Nothing on the wire; PCBs preferred over harness | Chris 2026-12-01 |
| T4 | 5 taps, 5 NTCs, ≤ 0.1 A per tap (66 mA balancing) | flex/design.md R1, R2; Chris: keep all five NTCs |
| T5 | Copper between tap and fuse as short as possible | a fuse protects only what is after it |

## Why the flex was not established
Paper only: the neck cleared its 100 ms target by 3 ms (T4-T5, 97 ms) with no heat loss counted, at ± 20 % print tolerance on 0.10 mm. Bend strain used typical moduli. No coupon was made.

## Options
| Option | Fused length | Bends | BMS change | Verdict |
|---|---|---|---|---|
| **A. Rigid tap board, chip fuse at each screw, catalog FFC** | all but mm | FFC, maker's fold test | none | **proposed**; compliance ⚠️ |
| B. Five ring-lug wires, fuses on the BMS | none of the wire (0.3-0.5 m each) | wire | new plug and fuses | fallback; a chafed wire is an unfused cell short; five crimps, NTCs need ten more wires or go |
| C. Same flex, chip fuses instead of necks | all but mm | custom flex, unproven | none | fixes fuses, not bending |
| D. Fuses on the BMS, flex kept | none of the flex | custom flex | fuses | fixes neither |
| E. Five small fused pucks with wires | all but mm | wire | new plug | most crimps; not studied further |

## Parts read
- **Fuse Vishay MFU1206FF00500P500** (doc 28747, 11-Mar-13 ✓): 0.5 A, 63 V DC, 50 A DC breaking, 0.66 Ω cold and 433 mV at 0.5 A typical. Pre-arcing > 1 h at 1.25×, < 5 s at 2×, < 1 ms at 10×. 0.5 A is the smallest 1206. Bourns SF-1206F050 (50 A at 63 V ✓) is a second source, 200 % in 60 s: slower.
- **FFC Molex 15020, 12-way 0.5 mm, gold** (987650-6631 rev 1, 2015 ✓): 0.5 A, 60 V, 730 Ω/km, 0.27 mm, polyester, 105 °C, 10 K flex cycles (series table). "Folded manually at +180° over a 4.00 mm radius, min. 20 cycles". 8 / 9 / 10 in (203 / 229 / 254 mm) same-side-contact parts active and in stock at DigiKey on 2026-12-01: 0150200131 / 133 / 135. MOQ ⚠️.
- **J201 FH12**: wants 0.30 ± 0.05 mm, gold plated ✓. Tin FFCs (98266, 15166, 15266) are out: gold contacts, tin cable. 0.27 mm is cable thickness; the tip with backer ⚠️ read the 15020 drawing.

## Fault check (hot fuse resistance, FFC 0.2 m, contacts 4 × 50 mΩ, board 0.25-0.5 Ω ⚠️ assumed)
One-cell short at J201: 1.17-1.29 A at 3.2 V (2.3-2.6×), inside the < 5 s guarantee; 0.92-1.01 A at 2.5 V (1.8-2.0×), not guaranteed. Below 2 × the sheet promises only > 1 h at 1.25 ×, so **a short on a cell under about 2.5-2.7 V may never open (≤ 1 A)**. FFC at 1.0 A heats about 9 K/s with no heat loss, so ≤ 45 K in 5 s. Short just after the fuse: 11 A across all four groups, 2.8 A across one, both under 50 A.

## Open
Movement after the screws are tight, and envelope (asked main-battery); S-loop tabs in FR4 (stress at that movement); FFC route, contact side (A or D), tip drawing; blown-fuse detection by firmware; interlock effect none expected (BMS unchanged) but not reviewed. The flex folder stays as the record; do not order it or its coupon.
