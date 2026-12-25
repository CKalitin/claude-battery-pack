# Harness quotation request, rev AI (2026-12-25)

Battery pack cable assemblies, for quotation, in two groups. Please price each cable separately.

**This is a request for a price. Please do not start production before an order is placed.** The drawings replace every earlier revision you hold. Changed since your last set: C02 (B+ wire now CNC Tech 1332-18 with a bare TE 34114 ring; LOAD+ 150, GND 380), C05 (pin 5 wire 160, stripped 19 to 20), C16 (L and N 280, FG 300, all three ends stripped 6 and tinned); C02 and C05 have one tie only, near the connector; C07 and C16 ship straight, with no loop (the length is the full wire length). C04, C06, C07, C08 and C09 keep their lengths.

## Group A: 8 cables
| Cable | What it is | Vendor buys |
|---|---|---|
| C02 | Power taps: Mini-Fit Jr 6-pin (3 used), 3 × 18 AWG tails 162 / 150 / 380 mm, M8 rings: TE 34114 on the 162 tail, Panduit PN18-56R-C on the other two. Two different wires, see the sheet | – |
| C04 | Coil adapter: Mini-Fit Jr 2-pin plug, 2 × 22 AWG 130 mm, free ends stripped 9.5 + tinned | – |
| C05 | Relay lead: Mini-Fit Jr 6-pin (3 used), 3 × 22 AWG 140 / 170 / 160 mm; two ends with Panduit DNF18-250FIB-M push-ons, one end stripped 19 to 20, not solder-dipped | – |
| C06 | Inverter remote: Mini-Fit Jr 2-pin to JST XHP-2, 2 × 22 AWG 170 mm | – |
| C07 | Push button with leads: Mini-Fit Jr 2-pin, 2 × 22 AWG 300 mm soldered to the switch lugs, booted | E-Switch PV1F240SS |
| C08 | LED board: Mini-Fit Jr 4-pin to 4-pin, 1:1, 4 × 22 AWG 160 mm | – |
| C09 | Fan with plug: fan leads trimmed to 110 mm, JST XHP-3 crimped | SameSky CFM-8015CF-130-301 |
| C16 | 120 V AC output lead: JST VHR-6N (3 pins used), 3 × 18 AWG, L and N 280, FG 300 mm, to three stripped ends, no terminal, stripped 6 and tinned | – |

## Group B: 8 more cables, as an option (folder `extras`)
| Cable | What it is | Vendor buys |
|---|---|---|
| C03 | Earth lead, 22 AWG 140 mm, Panduit M3 ring both ends | – |
| C10, C11, C12 | Single 10 AWG wires 130 / 390 / 280 mm, Panduit push-ons and M8 rings, two bare ends | – |
| C13, C14 | Two 10 AWG wires each, 340 / 280 and 170 / 290 mm, Anderson 261G2-LPBK contacts in PP45 housings, Panduit rings | – |
| C15 | 120 V AC input: inlet soldered on one end, C13 plug on the other, own earth ring | Schurter 3-144-633, L-com ACPWRC-C13LR |
| C17 | Six 18 AWG earth leads with Panduit rings; one is soldered to C15's inlet, one to C16's outlet | Qualtek 738W-X2/35 outlet |

**With group B, three things are made together:**
1. **C05 and C10:** C05's 160 mm wire is crimped with C10 into C10's push-on (sheet C10). Pull 2 samples first, each wire on its own.
2. **C15 and C17's inlet lead:** both soldered to the same inlet.
3. **C16 and C17's outlet lead:** C16's three ends and the outlet lead are soldered onto a Qualtek 738W-X2/35 outlet, which the vendor buys (sheet C17, the note on the outlet G end: heat shrink on L and N, two wires on the G lug). C16's plug and the earth ring must stay free to pass through a 24.5 mm square hole.

Price the outlet, its heat shrink and its soldering once, as "C16 with its outlet soldered on", not in C17, although the parts list shows them under C17. The other leads of C17 are shipped loose, one name label each. No ties on C15 or C17.

- **Quantity: please price 1 set and 2 sets** (one set = one of each cable).
- Parts lists with quantities **per set**: `bom.csv` (group A) and `extras/bom-extras.csv` (group B), wire as finished length, no cutting allowance. Drawings: `harness-sheets-AI.pdf` and `extras/harness-option-B-AI.pdf` (one page per cable; also as `Cxx.pdf`).
- Lengths in mm between the datums printed on each sheet; the Length column on each sheet sets the tolerance.

## Tests (every assembly)
- 100 % continuity and pin-to-pin, no shorts.
- **Pull test** 10 s, joint must not move: **20 N** on every 18–22 AWG crimp and solder joint.
- **26 AWG crimps (C09 fan):** destructive pull on 2 sample crimps per setup, ≥ 13 N (IPC/WHMA-A-620); no proof pull above 10 N on production leads.
- **C05 push-ons:** also a destructive pull on 2 extra sample crimps, ≥ 44.5 N.
- **C02 B+ (nickel-coated wire):** millivolt drop and destructive pull on 2 extra samples of each crimp.
- **10 AWG crimps (C10 to C14):** destructive pull on 1 sample of each type. C13 and C14: also the millivolt reading on the sheet, before the pull.
- **C15 and C16 with inlet and outlet on:** insulation 500 V DC, L and N tied together against earth, ≥ 100 MΩ; earth continuity ≤ 0.1 Ω at 10 A for 60 s. Tests marked CUSTOMER on the sheets are not yours.
- Workmanship: IPC/WHMA-A-620 class 2.

## Notes
- Labels: heat-shrink labels with the text on each sheet.
- C13 and C14: Anderson gives no strip length on the sheet we have. Please use Anderson's strip length and tool for 261G2-LPBK, and tell us whether it accepts the CNC Tech 1332-10 wire (41 strands). A 105/30 wire is accepted instead: limits on the sheets.
- Please quote the unit price of each cable at 1 set and at 2 sets and the lead time. No substitution without approval: name any part you propose to substitute.
