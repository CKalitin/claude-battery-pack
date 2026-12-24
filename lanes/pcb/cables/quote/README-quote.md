# Harness quotation request, rev AH (2026-12-24)

Battery pack cable assemblies, for quotation: 8 cable assemblies, each separate. Every part has an exact maker part number.

**This is a request for a price. Please do not start production before an order is placed.** The drawings are final and replace every earlier revision you hold. Changed: C02 (LOAD+ 150, GND 380), C05 (pin 5 wire 160, stripped 19 to 20), C16 (L and N 280, FG 300); C02 and C05 have one tie only, near the connector; C07 and C16 ship straight, with no loop (the length is the full wire length). C04, C06, C07, C08 and C09 keep their lengths.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C02 | Power taps: Mini-Fit Jr 6-pin (3 used), 3 × 18 AWG tails 162 / 150 / 380 mm, Panduit 5/16 ring each | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C05 | Relay lead: Mini-Fit Jr 6-pin (3 used), 3 × 22 AWG 140 / 170 / 160 mm; two ends with Panduit DNF18-250FIB-M push-ons, one end stripped 19 to 20, not solder-dipped | – |
| C06 | Inverter remote: Mini-Fit Jr 2-pin to JST XHP-2, 2 × 22 AWG 170 mm | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C08 | LED board: Mini-Fit Jr 4-pin to 4-pin, 1:1, 4 × 22 AWG 160 mm | – |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C16 | 120 V AC output lead: JST VHR-6N (3 pins used), 3 × 18 AWG, L and N 280, FG 300 mm, to three stripped ends, no terminal, stripped 6 and tinned | – |

- **Quantity: please price 1 set and 2 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv` (wire as finished length, no cutting allowance). Drawings: `harness-sheets-AH.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint.
- **26 AWG crimps (C09 fan):** destructive pull on 2 sample crimps per setup, ≥ 13 N (IPC/WHMA-A-620); no proof pull above 10 N on production leads.
- **C05 push-ons:** also a destructive pull on 2 extra sample crimps, ≥ 44.5 N.
- Workmanship: IPC/WHMA-A-620 class 2.

## Notes
- Labels: heat-shrink labels with the text on each sheet.
- Please quote the unit price per set at 1 set and at 2 sets and the lead time. No substitution without approval: name any part you propose to substitute.
