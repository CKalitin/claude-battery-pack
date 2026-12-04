# Harness quotation request, rev S (2026-12-04)

Battery pack cable assemblies, released for quotation. Five cables, every part an exact maker part number.

## Scope
| Cable | What it is | Vendor buys |
|---|---|---|
| C04 | GV14 coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG, free ends stripped 9.5 + tinned | – |
| C07 | Lid push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C09 | Inverter fan with plug: fan leads trimmed, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C16 | 120 V AC output lead: JST VHR-6N, 18 AWG, splices to 14 AWG solid tails | – |
| C17 | Protective-earth bond leads: 18 AWG green/yellow, ring terminals, 4-wire splice ring | – |

- **Quantity: 5 sets** (one set = one of each cable above).
- Parts list with quantities **per set**: `bom.csv`. Drawings: `harness-sheets-S.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet governs tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Mains (C16, C17): hipot 1500 V AC for 1 s**, L and N joined to PE, trip ≤ 5 mA; earth continuity ≤ 0.1 Ω end to end.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint, 40 N per lead on the C17 splice ring; **13 N** on the 26 AWG fan crimps (C09; IPC/WHMA-A-620 minimum for 26 AWG).
- Workmanship: IPC/WHMA-A-620 class 2.

## Notes
- C17's splice ring (TE 35605) also takes one more 18 AWG green/yellow lead (110 mm, from cable C15, the AC input lead) and C17's inlet PE lead is soldered to the AC inlet bought for C15. C15 is not in this release; quote C17 with the ring crimped on its three C17 leads plus a 110 mm 18 AWG green/yellow tail ending in a stripped, tinned end, or quote it together with C15 when C15 is released.
- Not supplied by the vendor (customer steps): the CWT-9002 solder sleeves on C04, the outlet on C16 (customer presses the 14 AWG tails into it).
- Please quote unit price per set at 5 sets, lead time, and any part you propose to substitute (name it; no substitution without approval).
