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
