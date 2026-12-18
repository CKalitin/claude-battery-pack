# Home-build harness buy list: about CAD 200 of parts, plus CAD 260 to 600 of tools

18 Dec 2026. Covers every cable you now build yourself: C03, C12, C13, C14, C15, C17, and the outlet joints at the end of the vendor's C16. C10 and C11 join when the relay layout is settled (rev Y). Prices are DigiKey Canada, read 18 Dec 2026, before tax and shipping; terminal counts include about 3 spares each for trial crimps and the 20 N pull test.

## Two parts are on back order until 8 January

- **Klauke 41R8 lugs (C12, C14):** Rapid Online UK shows GBP 0.46 each, back order, due 8 Jan 2027; no Canadian stockist found. Shipping to Canada is not shown.
- **Klauke K05 crimper** for those lugs: same seller, also back order to 8 Jan, GBP 229 (about CAD 422).
- So C12 and C14 can't be built before mid-January unless a cheaper hex crimper and another lug source turn up. Everything else can be ordered today.

## The 10 AWG wire changed, because the specified wire doesn't exist in a size that fits

- The Powerpole 45 A contact (C13, C14) takes insulation up to 4.45 mm. No buyable UL3321 10 AWG is that thin: those found are 4.6 to 4.75 mm.
- The sheets now use **CNC Tech 1332-10 FEP** for C12 to C14: 10 AWG fine strand, 200 °C, 3.68 mm, sold by the foot in black and red. It is rated 300 V, which is plenty on a 12.8 V pack.
- The 600 V version (CNC Tech 1330) is sold only on 100 ft spools at CAD 417 each, CAD 835 for the 1 m you need.
- ⚠️ The 3.68 mm comes from DigiKey's listing: measure it when it arrives (it must be 3.05 to 4.45 mm).

## Parts

| Line | Part | For | Buy | Price each | Line total |
|---|---|---|---|---|---|
| 1 | Panduit PN18-6R-C ring, M3, 22-18 AWG (red) | C03, C17 | 11 | 2.13 | 23.38 |
| 2 | Panduit P18-8R-C bare ring, M4 | C17 front bond | 4 | 1.02 | 4.08 |
| 3 | TE 35605 PIDG ring, M4, 12-10 AWG (yellow): the PE splice | C17 | 4 | 2.48 | 9.92 |
| 4 | Panduit PN10-56R-D ring, M8, 12-10 AWG (yellow) | C13 | 4 | 1.40 | 5.60 |
| 5 | Panduit FSD82-12-C ferrule, 10 AWG | C12 | 4 | 1.05 | 4.20 |
| 6 | Anderson 1327 red housing | C13 | 2 | 1.17 | 2.34 |
| 7 | Anderson 1327G6 black housing | C14 | 2 | 1.17 | 2.34 |
| 8 | Anderson 261G2-LPBK 45 A contact | C13, C14 | 5 | 1.70 | 8.50 |
| 9 | Klauke 41R8 90° tube lug, M8, 6 mm² (Rapid Online UK 12-2700) | C12, C14 | 10 | GBP 0.46 | about 8.54 |
| 10 | Schurter 3-144-633 inlet (⚠️ 0 in stock on DigiKey today) | C15, C17 | 1 | 4.11 | 4.11 |
| 11 | L-com ACPWRC-C13LR right-angle C13 (5 in stock) | C15 | 1 | 53.92 | 53.92 |
| 12 | Qualtek Q5-3X-1/4 heat shrink, 4 ft (inlet boots) | C15, C17 | 1 | 6.11 | 6.11 |
| 13 | Qualtek Q5-3X-3/8 heat shrink, 4 ft (C13 jacket, 10 AWG lug barrels) | C15, C12–C14 | 1 | 6.72 | 6.72 |
| 14 | WAGO 221-412 lever connector | C16 outlet joints | 4 | 0.93 | 3.72 |
| 15 | Panduit JN418-212-DN wire joint | C16 ground joint | 3 | 1.01 | 3.03 |
| 16 | 22 AWG green/yellow, CNC Tech 11047-22 (per ft) | C03 | 1 ft | 1.29 | 1.29 |
| 17 | 18 AWG UL1015 black and white, CNC Tech 1015-18 (per ft) | C15 | 2 ft each | 1.22 | 4.88 |
| 18 | 18 AWG green/yellow silicone, CNC Tech 3135-18 (per ft) | C17 | 6 ft | 2.26 | 13.56 |
| 19 | 10 AWG FEP, CNC Tech 1332-10 black -001 and red -004 (per ft) | C12–C14 | 2 ft each | 6.46 | 25.84 |
| 20 | 14 AWG **solid** copper, black, white, green, about 0.3 m each | C16 outlet tails | hardware store, by the metre | | about 5 |
| | **Parts total** | | | | **about CAD 197**, plus UK shipping for line 9 |

- Line 16 to 18 replace Alpha Wire, which DigiKey sells only on 100 ft spools (CAD 127 to 212 each). The replacements have the same gauge and ratings except line 18, which is silicone (600 V, 150 °C) because no short-length UL1015 green/yellow exists.
- Line 20: DigiKey has 14 AWG solid only on 100 ft spools (CAD 107 to 113 each). Any 14 AWG solid house wire (T90 or THHN) works: the outlet's IDC slots take 14 AWG solid only, never stranded.

## Tools

You already have the red, blue and yellow insulated-terminal crimper: it does lines 1, 3 and 4.

| Tool | For | Option | Price |
|---|---|---|---|
| Powerpole crimper, 15/30/45 A | lines 6 to 8 | iCrimp (Amazon.ca, the price main-battery saw; ⚠️ not rechecked) | CAD 34.99 |
| Ferrule crimper, 6 mm² | line 5 | IWISS HSC8 6-6, covers 0.25 to 6 mm² (Amazon.ca, ⚠️ not rechecked); Panduit's CT-1002 is CAD 735 and out of stock | CAD 19.79 |
| Hex crimper, 6 mm² | line 9 | Klauke K05, back order to 8 Jan (UK). A cheap hex ratchet crimper with a 6 mm² die is about CAD 77, but ⚠️ check its 6 mm² die takes the 6.5 mm lug barrel before buying | CAD 77 to 422 |
| Crimper for bare rings, 22-18 AWG | line 2 | Panduit CT-200, DigiKey (⚠️ Panduit's tool table for this ring could not be read; CT-200 is listed for its neighbours) | CAD 125.37 |
| Optional: 500 V insulation tester | the mains test | UNI-T UT501A, Duncan Instruments (⚠️ price from a search snippet) | CAD 179 |

- Tools total without the tester: about CAD 257 with the cheap hex crimper, CAD 602 with the Klauke K05.

## Checks still open before building

- **C12 ferrule:** test-fit one FSD82-12-C in the charger's output block first. If it doesn't fit, use bare 10 AWG, strip 12 to 13 mm, untinned.
- **41R8 with fine-strand wire:** Klauke rates it for class 2 stranding. Do one trial crimp on the 1332 wire and pull it before the real ones.
- **C13 and C14:** check the inverter's TB1 terminal block on the actual unit.
- **Wire OD:** measure the 1332 wire on arrival.

Sources: pricing helper 18 Dec 2026 (full table with URLs and stock: /home/claude/pcb-work/homebuild/prices.md); parts and lengths from make_sheets.py rev X (commit 07c224b5).
