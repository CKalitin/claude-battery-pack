# Home-build harness buy list: about CAD 280 of parts, plus about CAD 152 of tools

24 Dec 2026, from cable sheets rev AH. It covers every cable you build yourself: C03, C10 to C15 and C17, and the outlet joints at the end of the vendor's C16. C05, the relay coil cable, is not here: the vendor makes it, because it has a Mini-Fit plug. Its thin sense wire comes with a bare end that you crimp into C10's push-on. Prices are DigiKey Canada, before tax and shipping. Counts include spares for trial crimps and pull tests.

## Don't order from this list: main-battery is putting it in one DigiKey cart (24 Dec)

- **One cart for everything,** on [MB-28](https://projects.ckalitin.com/i/MB-28). The tools below are not part of these 20 lines.
- **The wire on lines 18 and 19 has margin,** and covers the final lengths.

- **C13 and C14 were wrong in rev AA.** The inverter's DC input has two red and two black contacts, and these cables use only one of each. The new version puts two wires on each pole, each with its own ring. C14's second wire goes to its own M4 screw in the negative busbar, with a smaller ring (line 20); the screw and washer are on the pack's main parts list. The quantities below now cover two wires per pole, with the same spares as before.
- **Don't cut any cable yet.** The design is changing for the one-night build, so some rev AH lengths are out of date. Rev AI will replace them. These cables may also be bought ready-made instead; then most of this list falls away.

## What changed since the 18 December list

- **Nothing waits for January any more.** The 90° Klauke lugs and their crimper are gone: C11 to C14 all end in the same straight Panduit ring.
- **C10 and C11 are added.** They use the same 10 AWG wire and the same push-on. The piggyback push-on is gone: it didn't fit beside the coil pin.
- **Shorter cables:** C10 to C14 were set from the model routes of 22 December. **All of those lengths are replaced by rev AH (24 Dec).**
- **Gone with the soldered outlet:** the WAGO connectors, the ground wire joint and the solid house wire.

## Parts

| Line | Part | For | Buy | Price each (CAD) | Line total (CAD) |
|---|---|---|---|---|---|
| 1 | [Panduit PN18-6R-C ring, M3, 22-18 AWG (red)](https://www.digikey.ca/en/products/detail/panduit-corp/PN18-6R-C/317909) | C03, C17 | 11 | 2.13 | 23.38 |
| 2 | [Panduit PN18-8R-C ring, M4, 22-18 AWG (red)](https://www.digikey.ca/en/products/result?keywords=PN18-8R-C) | C15, C17 (6 used, 1 trial crimp, 3 spare) | 10 | 2.29 | 22.90 |
| 3 | [TE 35605 ring, M4, 12-10 AWG (yellow): the earth splice](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/35605/293063) | **not needed** (24 Dec: each earth wire gets its own ring, line 2) | 0 | 2.48 | 0.00 |
| 4 | [Panduit PN10-56R-D ring, M8, 12-10 AWG (yellow)](https://www.digikey.ca/en/products/detail/panduit-corp/PN10-56R-D/451638) | C11 to C14 | 9 | 1.40 | 12.60 |
| 5 | [Panduit FSD82-12-C ferrule, 10 AWG](https://www.digikey.ca/en/products/detail/panduit-corp/FSD82-12-C/448673) | **not needed** (24 Dec: bare wire goes straight into the charger's clamp) | 0 | 1.05 | 0.00 |
| 6 | [Panduit DNF10-250FIB-D push-on, 12-10 AWG (relay pins 30 and 87)](https://www.digikey.ca/en/products/detail/panduit-corp/DNF10-250FIB-D/448080) | C10, C11 | 8 | 1.43 | 11.44 |
| 7 | [Anderson 1327 red housing](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/1327/10647415) | C13 | 3 | 1.17 | 3.51 |
| 8 | [Anderson 1327G6 black housing](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/1327G6/10650567) | C14 | 3 | 1.17 | 3.51 |
| 9 | [Anderson 261G2-LPBK 45 A contact](https://www.digikey.ca/en/products/detail/anderson-power-products-inc/261G2-LPBK/10650325) | C13, C14 | 7 | 1.70 | 11.90 |
| 10 | [Schurter 3-144-633 inlet, **from Newark**, part 80AK6874 (DigiKey is out of stock)](https://canada.newark.com/schurter/3-144-633/conn-iec-c14-inlet-10a-250vac/dp/80AK6874) | C15, C17 | 1 | 3.71 | 3.71 |
| 11 | [L-com ACPWRC-C13LR right-angle C13 (⚠️ check stock first)](https://www.digikey.ca/en/products/detail/l-com/ACPWRC-C13LR/24748204) | C15 | 1 | 53.92 | 53.92 |
| 12 | [Qualtek Q5-3X-1/4-01-QB48IN-25 heat shrink, 4 ft (inlet joints)](https://www.digikey.ca/en/products/detail/qualtek/Q5-3X-1-4-01-QB48IN-25/754972) | C15, C17 | 1 | 6.11 | 6.11 |
| 13 | [Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 4 ft (C13 plug jacket, C10's push-on, 10 AWG ring barrels)](https://www.digikey.ca/en/products/detail/qualtek/Q5-3X-3-8-01-QB48IN-25/754974) | C10 to C15 | 1 | 6.72 | 6.72 |
| 14 | [Qualtek Q2-F3X-1/4-01-QB48IN-25 heat shrink, 4 ft (outlet L and N joints)](https://www.digikey.ca/en/products/result?keywords=Q2-F3X-1%2F4-01-QB48IN-25) | C16 ends | 1 | 3.92 | 3.92 |
| 15 | [22 AWG green/yellow, CNC Tech 11047-22 (replaces the Alpha wire on the sheet)](https://www.digikey.ca/en/products/detail/cnc-tech/11047-22-1-0500-011-1-TS/) | C03, and the thin wire for C10's trial crimps | 3 ft | 1.29 | 3.87 |
| 16 | [18 AWG black and white, CNC Tech 1015-18](https://www.digikey.ca/en/products/detail/cnc-tech/1015-18-1-2000-001-1-TS/17799167) | C15 (3 ft leaves enough for a second try) | 3 ft each | 1.22 | 7.32 |
| 17 | [18 AWG green/yellow silicone, CNC Tech 3135-18](https://www.digikey.ca/en/products/detail/cnc-tech/3135-18-1-0500-011-1-TS/) | C15, C17 (9 ft leaves enough to remake the longest lead) | 9 ft | 2.26 | 20.34 |
| 18 | [10 AWG FEP, CNC Tech 1332-10, red -004](https://www.digikey.ca/en/products/result?keywords=1332-10-1-0100-004-1-TS) | C10, C11, C13 | 7 ft | 6.46 | 45.22 |
| 19 | [10 AWG FEP, CNC Tech 1332-10, black -001](https://www.digikey.ca/en/products/detail/cnc-tech/1332-10-1-0100-001-1-TS/22492528) | C12, C14 | 5 ft | 6.46 | 32.30 |
| 20 | [Panduit PN10-8R-L ring, M4, 12-10 AWG (yellow)](https://www.digikey.ca/en/products/result?keywords=PN10-8R-L) | C14, second wire | 3 | 2.89 | 8.67 |
| | **Parts total** | | | | **about 280** |

- Each part name links to its shop page (lines 14 and 18: a search for the exact part number).
- Lines 4, 6 and 14 were priced on 20 December and were in stock. Lines 2 and 20 were priced on 24 December. The other prices and stock are from 18 December.
- Lines 15 to 17 replace the Alpha wire numbers on the sheets: same gauge, 600 V.
- Cable ties and labels are not on this list.
- ⚠️ Lines 15 to 19 are cut to length by DigiKey, which may add a spooling fee per wire; I have not checked it.
- The Qualtek 738W-X2/35 outlet isn't here: it's on the pack's main parts list.

## Tools

You already have the red, blue and yellow insulated-terminal crimper. It fits lines 1 to 4, 6 and 20 by size, but ⚠️ Panduit lists only its own tools, which cost hundreds of dollars. So make a trial crimp of each kind and pull it before making the real ones.

| Tool | For | Option | Price (CAD) |
|---|---|---|---|
| Powerpole crimper, 15/30/45 A | line 9 | iCrimp, Amazon.ca (⚠️ price not rechecked) | 34.99 |
| **500 V insulation tester (needed, or borrow one)** | the mains tests on C15 and C17, build steps 0a and 17 | [Multicomp 72-9400A, Newark 88AK1228](https://canada.newark.com/multicomp-pro/72-9400a/insulation-resistance-tester-100v/dp/88AK1228) | 93.58 |
| **Digital bow scale, peak hold, up to 41 kg (90 lb)** | pull tests: 356 N is 36 kg. For the light pulls hang water for 10 s: 20 N is 2.1 kg (a full 2 L bottle plus a little); 36 N and 40 N are 4.1 kg (a full 4 L jug, weighed with the jug) | Princess Auto (price from main-battery, 24 Dec) | 22.99 |
| | | **Tools total, with the scale** | **about 152** |

**Check you have these** (⚠️ not in any cart, and I have no record either way):

- soldering iron and solder, for the inlet and outlet joints
- heat gun, for the heat shrink and C04's two solder sleeves
- wire stripper that takes 10 AWG
- labels for the cables
- a 12 V bench supply that gives 10 A, for the earth tests (on the pack's main tool list as T11, CAD 317, if you don't own one)

## Check before building

- **Measure the 10 AWG wire when it arrives.** It must be 3.05 to 4.0 mm over the insulation; the listing says 3.68. Thicker than 4.0 doesn't leave room for the thin wire in C10's push-on.
- **C10's push-on holds two wires:** C10 and C05's thin sense wire. ⚠️ Panduit doesn't list that pair, so strip 19 mm of the thin wire, fold the bare strands back on themselves, and twist the fold together with the thick wire's strands. **Slide 20 mm of the 3/8 heat shrink (line 13) over both wires before you crimp:** C05's plug blocks it afterwards. Crimp 2 samples this way first and pull each wire on its own: the 10 AWG must hold 356 N and the thin one 36 N. Build C10 only if both hold. Then shrink the sleeve right behind the push-on, so the thin wire isn't bent at the crimp.
- **C10 and C12 at the charger:** no ferrules. Bare 10 AWG, stripped 12 to 13 mm, not tinned, straight into the clamp.
- **C14's small ring (line 20):** before cutting the wire, try the M4 screw in the first ring, then measure the sleeve's diameter and how far it starts from the hole centre.
- **C13 and C14:** check the plugs against the inverter's own connector.
- **First charge:** after 30 minutes at 20 A, switch off, then check the two relay push-ons for heat. Panduit gives no current rating, but 20 A is normal for this size on 10 AWG wire.
