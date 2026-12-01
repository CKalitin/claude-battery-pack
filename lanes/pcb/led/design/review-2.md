# LED board review 2 (independent, board md5 a7a7b5fa, 2026-12-01): 0 BLOCKER, 3 MAJOR, 8 MINOR

| # | Finding | Action |
|---|---|---|
| M1 | Fuse can be bypassed through mask: GND copper and vias under F1's GND_IN end cap | GND_IN pour extended to z 271.4 under the cap; the two GND vias move (C42 cap on the other side); F1 axis y −77.0 |
| M2 | F1.2 joined GND by 4 × 0.35 mm spokes (≈ 190 A²s if shared, 48 if two) | 4 × 1.5 mm spokes (≈ 0.21 mm²) |
| M3 | gates.sh missed planted breaches | led_edge.py: every copper polygon vs outline and standoffs; mktemp; named notch exceptions |
| m1 | Exceptions list incomplete | re-list from led_edge.py after the route |
| m2 | Silk | pin digits at J1, F1 rating, 2.8 A |
| m3 | R1: 17.8 mA vs ±20 mA I_OK, 11 % margin | 820 Ω: ≈ 15.1 mA, 0.19 W in a 1206 |
| m4 | Stale numbers | being corrected |
| m5 | tower17 near_notch drops nine holes | main-battery: board drops all nine (267 holes, plain outline) |
| m6 | F1 overhang | axis moved 0.4 mm in; body to ≈ −79.7 |
| m7 | Fab notes (silk, peg, iron) | being corrected |
| m8 | 5 V via (−68.0, 279.3) carries 1.08 A at 2.78 A total (≈ 10 K rise, reviewer's IPC-2221 estimate) | accepted; that strip's links are re-placed in the new fill ⚠️ re-measure |

Reviewer verified (board a7a7b5fa, before these fixes): fuse path (GND_IN = J1.3, J1.4, F1.1, two tracks, one pour), J1 pin map, pixel land, 309 pixels, sync 313/313, 43.9 mV at 2.78 A. Not checked: DRC and parity (reviewer), fab outputs, J1 tail length, space behind F1, GND drop, thermals, edges, BMS-side GND spokes, current Schurter sheet, stock, NextPCB capability. F1 .PT packing is bulk 1000: confirm single-piece supply.
