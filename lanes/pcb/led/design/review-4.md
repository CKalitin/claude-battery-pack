# LED board review 4 (independent, draft 3, md5 892c1312, 2026-12-01): 0 BLOCKER, 1 MAJOR, 7 MINOR, 4 NOTE

| # | Finding | Action |
|---|---|---|
| M1 | GND copper and C42's GND via still near or under F1's pin-1 end cap (Schurter's cap length is not dimensioned) | GND_IN pour down to z 268.5, keep-out in led_fill.py to 268.2, C42's via moved to y −73.3; gate in led_edge.py: no GND copper or via in y −80...−74, z 268.8...283 |
| m1 | Nine pixels (41, 42, 118, 138, 292, 293, 295, 297, 299) reach their own cap only through back bridges | **Accepted:** their caps were moved for the edge rules and the header; 16 mA per pixel at most, nearest cap on the same strip 8-16 mm; bench: check those pixels for flicker |
| m2 | Gate gaps (via in pad, F1 spokes, same-distance exceptions) | added to led_edge.py; exceptions now keyed by position (0.5 mm) |
| m3 | J1.1 on 0.35 mm spokes | 1.2 mm spokes |
| m4 | Silk "1" and F1 text hidden after assembly | moved outside the bodies |
| m5 | No pin-1 mark, no assembly drawing | silk dot at VDD of every pixel (board and library); led-assembly-front.pdf and -back.pdf in fab/ |
| m6 | Quote says 8/8 mil, tracks are 0.200 mm | order 6/6 mil; fab notes |
| m7 | Stale intent.md, blank manufacturers | fixed |
| notes | Row-end data runs 0.6 mm from the edge without plane below (422 of 3712 mm); highest via 1.16 A; single-via strips ≤ 0.02 A | accepted, as reviewed |

Reviewer verified (draft 3): fuse path, 24 5 V pieces joined (worst drop 56 mV at 2.78 A with copper 20 % hot), edges, pixel lands and chain, 623 parts, CPL rotations (163 at 0°, 146 at 180°). Correction: of the m2 plants, the notch track was only run through led_edge.py, not DRC. Not checked: NextPCB rotation convention, F1 bend, cap length and body tolerance, J1 tails, current Schurter sheet, stock, GND drop, thermals, mask webs, outline against tower17, fab-notes statements on reflow/MSL/iron. It started one DRC below the memory floor I set (2373 MB against 2500).
