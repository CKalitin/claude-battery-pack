# Neck coupon (before any flex order)

`coupon.kicad_pcb` (64 × 60 mm, 9 strips: S1-S3 neck 0.08, S4-S6 0.10, S7-S9 0.12 mm × 3 mm, 35 µm copper, yellow coverlay over everything but the clip pads). Same fab, same stack as the flex.

| # | Step | Pass |
|---|---|---|
| 1 | Measure each neck width on the etched part (microscope) | S4-S6 within 0.08-0.12 |
| 2 | Resistance of each strip, 4-wire, 100 mA | within 15 % of the calculated value (0.10 neck 14.7 mΩ plus feeds) ⚠️ |
| 3 | 1.0 A for 10 min, S4: temperature of the neck | no damage, coverlay not discoloured |
| 4 | Current step from a supply **with a ≥ 3 mF capacitor and 10 mΩ shunt** (or a real LF105 cell behind a 0.1 Ω resistor): 3.3 A, S5: scope the current to the moment it stops | opens in < 100 ms (target), no arc or smoke that spreads |
| 5 | 4.3 A (T2-T3 level), S6; then the wide-tolerance end on 0.12 mm: 5.1 A (T1-T2) S7, **3.25 A (T4-T5, worst case of all) S8 and S9** | same; write the times |
| 6 | 1.2-1.4 A for 60 s on S1: does it open? | it may or may not: record it, the trace must not burn the film |
| 7 | 0.5 A for 30 min on S4 | nothing changes (balancing is 0.066 A) |
| 8 | Look for bare copper within 5 mm of the gap, and film hole size | gap stays under coverlay, no fragment free |

If the 0.10 does not open in 100 ms at 3.25 A: the 0.08, then 0.60 mm taps (not possible in 8 mm, so a 0603 fuse per tap), in that order. If the fab cannot hold 0.08-0.12: chip fuses.

## Bend test (added 2026-12-01: decides electro-deposited against rolled copper; same coupon, strips S4-S6, 0.50 mm feeds)
| # | Step | Pass |
|---|---|---|
| B1 | 4-wire resistance of S4, S5, S6 before bending, 100 mA | recorded |
| B2 | Bend the feed of S4 once round an 8 mm rod (R 4 mm, the tail's tightest bend), 90°, copper outside; hold, measure while bent | change < 2 % ⚠️ my limit, not a standard |
| B3 | S5: same, copper inside | as B2 |
| B4 | S6: 10 bends and straightenings at R 4 (the flex sees one; this is the margin for rework) | change < 5 %, no open |
| B5 | Microscope on the bend lines | no crack in copper or coverlay |
| B6 | Leave S4 bent 24 h at room temperature, measure again | no further change |
Bend the 0.50 mm feed, not the neck; the neck strips (S1-S3 and S7-S9) stay for the fuse steps. A pass at one fab says nothing about another fab's copper.

