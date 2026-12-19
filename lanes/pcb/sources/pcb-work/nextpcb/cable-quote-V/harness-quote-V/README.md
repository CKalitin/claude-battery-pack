# Harness quotation request, rev V (2026-12-16)

Battery pack cable assemblies, released for quotation: 9 cable assemblies (C15, C16 and C17 are joined as one lid harness). Every part has an exact maker part number.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C02 | Power taps: Mini-Fit Jr 6-pin (3 used), 3 × 18 AWG tails 162 / 120 / 340 mm, Panduit 5/16 ring each | – |
| C03 | Chassis reference lead: 22 AWG green/yellow, 140 mm, M3 ring both ends | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C06 | Inverter remote: Mini-Fit Jr 2-pin to JST XHP-2, 2 × 22 AWG 170 mm | – |
| C08 | LED board: Mini-Fit Jr 4-pin to 4-pin, 1:1, 4 × 22 AWG 160 mm | – |
| C18 | Temperature probe with plug: probe leads cut to 200 mm, Mini-Fit Jr 2-pin crimped | TEWA TT02-10KC8-T105-1500 |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C15 + C16 + C17 | **One joined lid harness.** C15: 120 V AC input, 2 × 18 AWG 320 mm, soldered + booted on the inlet's L/N lugs, L-com right-angle C13 at the other end. C16: 120 V AC output lead, JST VHR-6N, 18 AWG, joined to 14 AWG solid tails with WAGO 221-412 lever connectors. C17: protective-earth leads, 18 AWG green/yellow, ring terminals, a 4-wire splice ring, PE lead soldered on an IEC C14 inlet. C17's outlet PE lead is crimped in C16's ground joint | Schurter 3-144-633 inlet (C17), L-com ACPWRC-C13LR (C15) |

- **Quantity: please price 1 set and 2 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv`. Drawings: `harness-sheets-V.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Mains (C15 + C16 + C17 joined): hipot 1500 V AC for 1 s**, L and N joined to PE, trip ≤ 5 mA; earth continuity ≤ 0.1 Ω end to end.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp, solder joint and WAGO clamp; 40 N per lead on the C17 splice ring.
- **24 and 26 AWG crimps (C18 probe, C09 fan):** destructive pull on 2 sample crimps per setup, ≥ 29.3 N for 24 AWG (Molex) and ≥ 13 N for 26 AWG (IPC/WHMA-A-620); no proof pull above 10 N on production leads.
- Workmanship: IPC/WHMA-A-620 class 2.

## First-article checks (report with the first set)
- C15 inlet joints: Schurter does not dimension the inlet lug hole; please tell us the joint method used.
- C15 L-com ACPWRC-C13LR: please confirm availability at 1-2 pieces, or name an alternate right-angle rewireable C13 (14–18 AWG, 15 A 250 V, UL/CSA) for approval.

- C18 probe: TEWA does not publish the single-core insulation OD; please report it. If under 1.70 mm, build up with heat shrink under the insulation grip.

## Notes
- Labels: heat-shrink labels with the text on each sheet.
- Please quote the unit price per set at 1 set and at 2 sets and the lead time. No substitution without approval: name any part you propose to substitute.
