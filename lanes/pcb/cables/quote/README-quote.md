# Harness quotation request, rev U (2026-12-04)

Battery pack cable assemblies, released for quotation. Ten cables; every part has an exact maker part number.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C02 | Power taps: Mini-Fit Jr 6-pin (3 used), 3 × 18 AWG tails 162 / 120 / 340 mm, Panduit 5/16 ring each | – |
| C03 | Chassis reference lead: 22 AWG green/yellow, 140 mm, M3 ring both ends | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C06 | Inverter remote: Mini-Fit Jr 2-pin to JST XHP-2, 2 × 22 AWG 170 mm | – |
| C08 | LED board: Mini-Fit Jr 4-pin to 4-pin, 1:1, 4 × 22 AWG 160 mm | – |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C15 + C16 + C17 | **One joined lid harness.** C15: 120 V AC input, 2 × 18 AWG 320 mm, soldered + booted on the inlet's L/N lugs, L-com right-angle C13 at the other end. C16: 120 V AC output lead, JST VHR-6N, 18 AWG, splices to 14 AWG solid tails. C17: protective-earth leads, 18 AWG green/yellow, ring terminals, a 4-wire splice ring, PE lead soldered on an IEC C14 inlet. C17's outlet PE lead is crimped in C16's ground joint | Schurter 3-144-633 inlet (C17), L-com ACPWRC-C13LR (C15) |

- **Quantity: 5 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv`. Drawings: `harness-sheets-T.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Mains (C15 + C16 + C17 joined): hipot 1500 V AC for 1 s**, L and N joined to PE, trip ≤ 5 mA; earth continuity ≤ 0.1 Ω end to end.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint; 40 N per lead on the C17 splice ring; **13 N** on the 26 AWG fan crimps (C09; IPC/WHMA-A-620 minimum for 26 AWG).
- Workmanship: IPC/WHMA-A-620 class 2.

## First-article checks (report with the quote or the first set)
- C15 inlet joints: Schurter does not dimension the lug hole; hook the wire through it, or wrap ≥ 180° round the 3.5 × 0.8 lug if the hole clears < 1.5 mm. Tell us which you used.
- C15 C13 clamp: 20 N pull on the three leads at the cord clamp (over the 40 mm heat-shrink jacket).

- C15 C13 connector L-com ACPWRC-C13LR: please confirm availability at 5 pieces; if you propose an alternate right-angle rewireable C13 (14-18 AWG, 15 A 250 V, UL/CSA), name it for approval.

## Not in this quote (will follow in a later revision)
| Cable | Why |
|---|---|
| C05, C10, C11 | Relay wiring: relay position and its 6.3 mm tab connections are under review |
| C12, C13, C14 | 10 AWG charger / inverter leads: wire, ring and ferrule part numbers not yet fixed |

## Notes
- Left for the customer (not supplied, not fitted): solder sleeves on the C04 free ends; the outlet on C16 (the customer presses the 14 AWG tails into it); fitting the inlet into the lid.
- Labels, ties: vendor's standard heat-shrink labels with the text on each sheet; nylon cable ties as each sheet says.
- Please quote the unit price per set at 5 sets, the lead time, and any part you propose to substitute (name it; no substitution without approval).
