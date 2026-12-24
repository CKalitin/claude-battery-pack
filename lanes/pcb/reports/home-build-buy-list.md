# Home-build harness buy list: about CAD 270 of parts, plus about CAD 180 of tools

24 Dec 2026, from cable sheets rev AG. It covers every cable you build yourself: C03, C10 to C15 and C17, and the outlet joints at the end of the vendor's C16. C05, the relay coil cable, is not here: the vendor makes it, because it has a Mini-Fit plug. Its thin sense wire comes with a bare end that you crimp into C10's push-on. Prices are DigiKey Canada, before tax and shipping. Counts include spares for trial crimps and pull tests.

## Don't order from this list: main-battery is putting it in one DigiKey cart (24 Dec)

- **One cart for everything,** on [MB-28](https://projects.ckalitin.com/i/MB-28). The tools below are not part of these 20 lines.
- **The wire on lines 18 and 19 has margin,** so it can be bought before the final lengths. Nothing gets cut until those are in.

- **C13 and C14 are wrong in rev AA.** The inverter's DC input has two red and two black contacts, and these cables use only one of each. The new version puts two wires on each pole, each with its own ring. C14's second wire goes to its own M4 screw in the negative busbar, with a smaller ring (line 20); the screw and washer are on the pack's main parts list. The quantities below now cover two wires per pole, with the same spares as before. Still open: the cable lengths.
- **Don't cut C10, C11 or C12 yet either.** Their lengths wait for the next CAD run.

## What changed since the 18 December list

- **Nothing waits for January any more.** The 90° Klauke lugs and their crimper are gone: C11 to C14 all end in the same straight Panduit ring.
- **C10 and C11 are added.** They use the same 10 AWG wire and the same push-on. The piggyback push-on is gone: it didn't fit beside the coil pin.
- **Shorter cables:** C10 to C14 were set from the model routes of 22 December (140, 320 and 260 mm for C10 to C12). **The 310 mm for C13 and 160 mm for C14 are void (24 Dec): don't cut to them.** New lengths follow.
- **Gone with the soldered outlet:** the WAGO connectors, the ground wire joint and the solid house wire.

## Parts

| Line | Part | For | Buy | Price each (CAD) | Line total (CAD) |
|---|---|---|---|---|---|
| 1 | [Panduit PN18-6R-C ring, M3, 22-18 AWG (red)](https://www.digikey.ca/en/products/detail/panduit-corp/PN18-6R-C/317909) | C03, C17 | 11 | 2.13 | 23.38 |
| 2 | [Panduit P18-8R-C bare ring, M4](https://www.digikey.ca/en/products/detail/panduit-corp/P18-8R-C/450198) | C17 | 4 | 1.02 | 4.08 |
| 3 | [TE 35605 ring, M4, 12-10 AWG (yellow): the earth splice](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/35605/293063) | C15, C17 | 4 | 2.48 | 9.92 |
| 4 | [Panduit PN10-56R-D ring, M8, 12-10 AWG (yellow)](https://www.digikey.ca/en/products/detail/panduit-corp/PN10-56R-D/451638) | C11 to C14 | 9 | 1.40 | 12.60 |
| 5 | [Panduit FSD82-12-C ferrule, 10 AWG](https://www.digikey.ca/en/products/detail/panduit-corp/FSD82-12-C/448673) | C10, C12 | 5 | 1.05 | 5.25 |
| 6 | [Panduit DNF10-250FIB-D push-on, 12-10 AWG (relay pins 30 and 87)](https://www.digikey.ca/en/products/detail/panduit-corp/DNF10-250FIB-D/448080) | C10, C11 | 8 | 1.43 | 11.44 |
| 7 | [Anderson 1327 red housing](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/1327/10647415) | C13 | 3 | 1.17 | 3.51 |
| 8 | [Anderson 1327G6 black housing](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/1327G6/10650567) | C14 | 3 | 1.17 | 3.51 |
| 9 | [Anderson 261G2-LPBK 45 A contact](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/261G2-LPBK/10650325) | C13, C14 | 7 | 1.70 | 11.90 |
| 10 | [Schurter 3-144-633 inlet (⚠️ was out of stock on 18 Dec, check first)](https://www.digikey.ca/en/products/detail/schurter-inc/3-144-633/21665437) | C15, C17 | 1 | 4.11 | 4.11 |
| 11 | [L-com ACPWRC-C13LR right-angle C13 (⚠️ check stock first)](https://www.digikey.ca/en/products/detail/l-com/ACPWRC-C13LR/24748204) | C15 | 1 | 53.92 | 53.92 |
| 12 | [Qualtek Q5-3X-1/4-01-QB48IN-25 heat shrink, 4 ft (inlet joints)](https://www.digikey.ca/en/products/detail/qualtek/Q5-3X-1-4-01-QB48IN-25/754972) | C15, C17 | 1 | 6.11 | 6.11 |
| 13 | [Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 4 ft (C13 plug jacket, 10 AWG ring barrels)](https://www.digikey.ca/en/products/detail/qualtek/Q5-3X-3-8-01-QB48IN-25/754974) | C11 to C15 | 1 | 6.72 | 6.72 |
| 14 | [Qualtek Q2-F3X-1/4-01-QB48IN-25 heat shrink, 4 ft (outlet L and N joints)](https://www.digikey.ca/en/products/result?keywords=Q2-F3X-1%2F4-01-QB48IN-25) | C16 ends | 1 | 3.92 | 3.92 |
| 15 | [22 AWG green/yellow, CNC Tech 11047-22 (replaces the Alpha wire on the sheet)](https://www.digikey.ca/en/products/detail/cnc-tech/11047-22-1-0500-011-1-TS/) | C03, and the thin wire for C10's trial crimps | 3 ft | 1.29 | 3.87 |
| 16 | [18 AWG black and white, CNC Tech 1015-18](https://www.digikey.ca/en/products/detail/cnc-tech/1015-18-1-2000-001-1-TS/17799167) | C15 | 2 ft each | 1.22 | 4.88 |
| 17 | [18 AWG green/yellow silicone, CNC Tech 3135-18](https://www.digikey.ca/en/products/detail/cnc-tech/3135-18-1-0500-011-1-TS/) | C15, C17 | 6 ft | 2.26 | 13.56 |
| 18 | [10 AWG FEP, CNC Tech 1332-10, red -004](https://www.digikey.ca/en/products/result?keywords=1332-10-1-0100-004-1-TS) | C10, C11, C13 | 7 ft | 6.46 | 45.22 |
| 19 | [10 AWG FEP, CNC Tech 1332-10, black -001](https://www.digikey.ca/en/products/detail/cnc-tech/1332-10-1-0100-001-1-TS/22492528) | C12, C14 | 5 ft | 6.46 | 32.30 |
| 20 | [Panduit PN10-8R-L ring, M4, 12-10 AWG (yellow)](https://www.digikey.ca/en/products/result?keywords=PN10-8R-L) | C14, second wire | 3 | 2.89 | 8.67 |
| | **Parts total** | | | | **about 270** |

- Each part name links to its DigiKey page (lines 14 and 18: a search for the exact part number).
- Lines 4, 6 and 14 were priced on 20 December and were in stock. Line 20 was priced on 24 December. The other prices and stock are from 18 December.
- Lines 15 to 17 replace the Alpha wire numbers on the sheets: same gauge, 600 V.
- Cable ties and labels are not on this list.
- ⚠️ Lines 15 to 19 are cut to length by DigiKey, which may add a spooling fee per wire; I have not checked it.
- The Qualtek 738W-X2/35 outlet isn't here: it's on the pack's main parts list.

## Tools

You already have the red, blue and yellow insulated-terminal crimper. It fits lines 1, 3, 4 and 6 by size, but ⚠️ Panduit lists only its own tools, which cost hundreds of dollars. So make a trial crimp of each kind and pull it before making the real ones.

| Tool | For | Option | Price (CAD) |
|---|---|---|---|
| Powerpole crimper, 15/30/45 A | line 9 | iCrimp, Amazon.ca (⚠️ price not rechecked) | 34.99 |
| Ferrule crimper, 6 mm² | line 5 | IWISS HSC8 6-6, Amazon.ca (⚠️ price not rechecked) | 19.79 |
| Crimper for bare rings, 22-18 AWG | line 2 | Panduit CT-200, DigiKey (listed by Panduit for 22-18 AWG bare rings) | 125.37 |
| | | **Tools total** | **about 180** |
| Optional: 500 V insulation tester | the mains test | UNI-T UT501A, Duncan Instruments (⚠️ price from a search snippet) | 179 |

**Check you have these** (⚠️ not in any cart, and I have no record either way):

- soldering iron and solder, for the inlet and outlet joints
- heat gun, for the heat shrink and C04's two solder sleeves
- wire stripper that takes 10 AWG
- labels for the cables

## Check before building

- **Measure the 10 AWG wire when it arrives.** It must be 3.05 to 4.45 mm over the insulation; the listing says 3.68.
- **C10's push-on holds two wires:** C10 and C05's thin sense wire. ⚠️ Panduit doesn't list that pair, so crimp 2 samples first and pull each wire on its own: the 10 AWG must hold 356 N and the thin one 36 N. Build C10 only if both hold. Then shrink 20 mm of the 3/8 heat shrink (line 13) over both wires behind the push-on, so the thin wire isn't bent at the crimp.
- **C10 and C12 ferrules:** test-fit one in the charger's output block. If it doesn't fit, use bare 10 AWG, stripped 12 to 13 mm, not tinned.
- **C14's small ring (line 20):** before cutting the wire, try the M4 screw in the first ring, then measure the sleeve's diameter and how far it starts from the hole centre.
- **C13 and C14:** check the plugs against the inverter's own connector.
- **First charge:** after 30 minutes at 20 A, switch off, then check the two relay push-ons for heat. Panduit gives no current rating, but 20 A is normal for this size on 10 AWG wire.
