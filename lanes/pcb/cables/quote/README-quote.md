# Harness quotation request, rev X (2026-12-18)

Battery pack cable assemblies, released for quotation: 7 cable assemblies, each separate. Every part has an exact maker part number.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C02 | Power taps: Mini-Fit Jr 6-pin (3 used), 3 × 18 AWG tails 162 / 120 / 340 mm, Panduit 5/16 ring each | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C06 | Inverter remote: Mini-Fit Jr 2-pin to JST XHP-2, 2 × 22 AWG 170 mm | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C08 | LED board: Mini-Fit Jr 4-pin to 4-pin, 1:1, 4 × 22 AWG 160 mm | – |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C16 | 120 V AC output lead: JST VHR-6N (3 pins used), 3 × 18 AWG 270 mm to three stripped ends, no terminal, not tinned (strip 11 / 11 / 12.7) | – |

- **Quantity: please price 1 set and 2 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv`. Drawings: `harness-sheets-X.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint.
- **26 AWG crimps (C09 fan):** destructive pull on 2 sample crimps per setup, ≥ 13 N (IPC/WHMA-A-620); no proof pull above 10 N on production leads.
- Workmanship: IPC/WHMA-A-620 class 2.

## Priced extras: C12, C13, C14 (budget only, folder `extras/`)
Please price these three separately, **per set at 1, 2 and 5 sets**. Their sheets are stamped budget quote only: a few details are still being confirmed, so we would order them later on released drawings.

| Cable | What it is | Parts |
|---|---|---|
| C12 | Charger negative: 10 AWG black, 225 mm, ferrule to a 90° M8 tube lug | Panduit FSD82-12-C ferrule; Klauke 41R8 lug |
| C13 | Inverter positive: 10 AWG red, 340 mm, Anderson Powerpole to an M8 ring | Anderson 1327 housing (red) and 261G2-LPBK contact; Panduit PN10-56R-D ring |
| C14 | Inverter negative: 10 AWG black, 235 mm, Anderson Powerpole to a 90° M8 tube lug | Anderson 1327G6 housing (black) and 261G2-LPBK contact; Klauke 41R8 lug |

- Wire: UL3321 10 AWG, 600 V, 150 °C, insulation OD ≤ 4.45 mm (the Powerpole contact limit). Please name the wire you would use.
- Klauke 41R8 (90° angled tube lug, 6 mm², M8): please tell us whether you can source it, or whether we should supply it.
- Parts list per set: `extras/bom-extras.csv`.

## Notes
- Labels: heat-shrink labels with the text on each sheet.
- Please quote the unit price per set at 1 set and at 2 sets and the lead time. No substitution without approval: name any part you propose to substitute.
