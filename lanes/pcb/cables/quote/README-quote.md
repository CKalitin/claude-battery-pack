# Harness quotation request, rev S (2026-12-04)

Battery pack cable assemblies, released for quotation. Six cables; every part has an exact maker part number.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C03 | Chassis reference lead: 22 AWG green/yellow, 140 mm, M3 ring both ends | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C16 + C17 | **One joined assembly.** C16: 120 V AC output lead, JST VHR-6N, 18 AWG, splices to 14 AWG solid tails. C17: protective-earth leads, 18 AWG green/yellow, ring terminals, a 4-wire splice ring, PE lead soldered on an IEC C14 inlet. C17's outlet PE lead is crimped in C16's ground joint | Schurter 3-144-633 inlet (C17) |

- **Quantity: 5 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv`. Drawings: `harness-sheets-S.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Mains (C16 + C17 joined): hipot 1500 V AC for 1 s**, L and N joined to PE, trip ≤ 5 mA; earth continuity ≤ 0.1 Ω end to end.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint; 40 N per lead on the C17 splice ring; **13 N** on the 26 AWG fan crimps (C09; IPC/WHMA-A-620 minimum for 26 AWG).
- Workmanship: IPC/WHMA-A-620 class 2.

## Notes
- Left for the customer (not supplied, not fitted): solder sleeves on the C04 free ends; the outlet on C16 (the customer presses the 14 AWG tails into it); the inlet's L and N lugs and C17's loose charger PE end (they go to a later cable, C15).
- Labels, ties: vendor's standard heat-shrink labels with the text on each sheet; nylon cable ties as each sheet says.
- Please quote the unit price per set at 5 sets, the lead time, and any part you propose to substitute (name it; no substitution without approval).
