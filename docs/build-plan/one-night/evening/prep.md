# Prep by task: what can be bought, shortened or must stay (25 Dec 2026)

**Buying every lead and taking the small shortcuts brings prep from about 26 h to about 18 h. It doesn't become a one-night build.** What remains is the shell, the bay, the decks, the cell stack and wiring the unit. No shop or SendCutSend service I found takes that work away.

| Hand work before the evening, one pair of hands | Likely | Bad |
|---|---|---|
| **(a) Chris buys all leads**, with the shortcuts below | **18.2 h** | 32.1 h |
| (a) without the shortcuts | 19.7 h | 33.6 h |
| **(b) Chris makes his eight leads himself**, with the shortcuts | **24.6 h** | 43.0 h |
| (b) without the shortcuts | 25.9 h | 44.3 h |

- **In both:** the vendor makes the small-connector cables C02, C04 to C09 and C16. Cost and delivery are in the next section.
- **Not in either:** board soldering, flashing and testing, 26 h in the plan's own figures. Counting parcels and inspecting cells, 2.3 h, which Chris does anyway or has done.
- **Second person:** 3.7 h of these hours need one.
- **With the evening** (9.6 h): about 28 h for (a) and 34 h for (b).
- All minutes are human hand-work estimates; nothing has been timed. The figure of 28 h in `part2.md` includes parcels and cells.

## Cables: money and delivery
**The small cables can set the build date.** Nothing is ordered, and both vendors still hold older drawings than the current rev AI, so every price below has to be confirmed.

| Cable | NextPCB, 1 set, quotes of 21 and 22 Dec | PCBWay, quote of 18 Dec ⚠️ |
|---|---|---|
| C02 board supply | USD 44.08 | 23.15 |
| C04 contactor coil | 66.12 | 2.90 |
| C05 charger relay | **no quote** | **no quote** |
| C06 inverter remote | 66.12 | 3.40 |
| C07 lid button | 110.19 | 32.51 |
| C08 LED board | 66.12 | 4.59 |
| C09 fan | 110.19 | 38.08 |
| C16 mains out | 22.04 | 50.88 (older drawing) |
| **Seven cables** | **484.86** | **155.52** |
| With shipping, estimate: USD 37.88 and a 5 % fee, as `harness` reckons for NextPCB | about 549 | about 203 |
| Delivery | 5 to 7 working days to build, plus shipping | **not given for any cable** |

⚠️ PCBWay's sheet gives no currency and may be a rate for five sets.

**The other eight leads, only for (a):**

| Lead | Price | Source |
|---|---|---|
| C03 | USD 12.56 | PCBWay, 18 Dec, older drawing ⚠️ |
| C15 with its inlet | 157.24 | same |
| C17 with the lid's earth leads | 60.49 | same |
| C10 to C14, five leads | 110 to 330 | **estimate**: USD 22 to 66 each, like NextPCB's simpler cables |
| Soldering the outlet onto C16 | not priced | – |
| **Eight leads** | **about 340 to 560** | part quote, part estimate |
| Delivery | **no figure from any vendor** | asked in the emails sent on 29 Dec (PCB-30), no answer yet |

- **Cost of (a), small cables included:** about USD 890 to 1,110 with NextPCB's small cables, or 540 to 760 with PCBWay's old prices.
- **Cost of (b):** about USD 549 or 203 for the small cables, and the Powerpole crimper at about CAD 35.
- **What the money buys:** 6.2 h of making leads and about 13 min of checking them.
- **C05 is in neither sum**, because nobody has priced it.
- **Date, an example:** ordered on 4 January, NextPCB's seven cables are built by 11 to 13 January and arrive about 14 to 18 January, if shipping takes 3 to 5 days as for the boards ⚠️. The control board comes later than the 11 January first expected; PCBWay sets the new date after our answer (2 January). So either could come last ⚠️.
- **Waiting for prices:** Chris decided "Send both" on 29 Dec. PCBWay and NextPCB have been asked to price all 16 cables ready-made, 1 and 2 sets, on the current drawings ([PCB-30](https://projects.ckalitin.com/i/PCB-30)). Nothing is ordered. The DigiKey lines for C03, C10 to C15 and C17 stay in the cart, unpaid, until Chris accepts a price.

## SendCutSend: nothing to add
Services read on its public pages on 25 Dec 2026. **No service change and no new part change comes out of this list.** The two cut changes in `part1b.md` are separate and about fit; they are already in the model.

| Idea | Answer |
|---|---|
| Keep paint out of the 14 body threads | No: "Tapped holes are not plugged before coating; expect to chase threads after" ([powder coating](https://sendcutsend.com/guidelines/powder-coating)) |
| M4 press nuts instead of those threads; they are capped before coating | They don't fit: 6.9 mm from centre to edge is needed, so a tab about 14 mm high. Ours are 8 mm. Wider tabs mean a new shell design |
| Tap deck 2's four M3 holes | No: G10 is not among the [materials it taps](https://sendcutsend.com/services/tapping/) |
| Threads in the end plates' edges instead of captive nuts | No: it doesn't [drill into a cut edge](https://sendcutsend.com/faq/can-you-drill-holes-into-the-side-of-my-parts/) |
| Plated copper, so it needs no cleaning | Nickel only, by [custom quote](https://sendcutsend.com/guidelines/plating); no price. It adds a new joint surface to prove. I wouldn't |
| Tumbled copper | Takes parts up to 4 × 7 in. The copper is deburred already, and [bare copper darkens again](https://sendcutsend.com/blog/comparing-appearances-of-sheet-metal-deburred-parts/) either way |

**Rods cut to length:** no shop found with both a price and a tolerance for M6 at 324.5 mm, and none in Canada. [Speedy Fixings, UK](https://www.speedyfixings.com/product/m6-stainless-316-a4-threaded-rod/) cuts A4 rod to a length you state, GBP 1.07 a piece (for which length isn't clear), tolerance and shipping to Canada not stated. Ours must match within 0.5 mm. The rods are in the orders already, so a cut-off wheel is the better way.

**A SHOP DOES IT** therefore stands beside no task. I asked no shop, and found no published price that fits.

## The shortcuts
Together **77 min in (b), 90 min in (a)**, all my estimates. They need a cut-off wheel, a cordless driver with a low clutch, a 10 mm hole punch and heat-shrink; prices not looked up, and Chris may own some.

None of them drops a safety check. Where a check gets lighter, its twin is in the table.

## Every task, largest first
Minutes: `estimate-independent.csv`; leads from the plan's own minutes; the four `order.md` rows are my estimates.

| Min, likely (bad) | Task | Step | Verdict | Why, or what changes |
|---|---|---|---|---|
| 108 (186) | Trial crimps, all kinds (6.1 to 6.5) | 6 | BUY IT MADE | nothing to try if nothing is crimped here |
| 94 (162) | C15 mains in: charger end, inlet end, earth, test | 6 | BUY IT MADE | vendor tests at 500 V |
| 48 (80) | Deck 1: posts, brackets, charger, its terminals | 9.20 | STAYS | charger inside is a requirement; terminals need 1.5 N·m each |
| 46 (75) | Cut and bevel four M6 rods | 10.2 | SIMPLIFY | cut-off wheel instead of a hacksaw: 25 min. No shop found that sells 324.5 mm with a tolerance (notes below) |
| 45 (80) | Rehearsal in the shell, pack bars marked | order.md | STAYS | the test of the whole evening; finds a misfit at 3.2 V instead of 13 V |
| 42 (70) | Deck 2: four M3 threads in G10, posts, inverter | 9.21 | SIMPLIFY | cordless driver on its lowest clutch for the taps: about 6 min. SendCutSend doesn't tap G10 |
| 36 (60) | Clamp the stack to 3 to 7 kN | 10.4 | STAYS | EVE's limits; the running torque of each nut must be found |
| 36 (70) | Deck height with shims (two people) | 10.6 | STAYS | these shims alone set the height at the main − joint; the rehearsal checks them |
| 34 (52) | Clean nine copper parts and the shunt | 9.4 | SIMPLIFY | SendCutSend already deburrs them. Rub only the faces that carry current, wipe the rest: about 12 min. Twin: lamp check of each face, joint voltage at 40 A |
| 32 (55) | Build the stack (two people) | 10.3 | STAYS | every cell is metered on its way in |
| 31 (54) | C17 six earth leads | 6 | BUY IT MADE | vendor crimps it |
| 28 (46) | Inverter: switches, first run, floating output | 8.3 | STAYS | a test of a bought part; decides the earth wiring |
| 28 (46) | Bay a day later: 4 nuts, tape, 5 A at 4 joints | 9.23 | STAYS | the only joint test before these are buried |
| 28 (48) | C16: outlet soldered on (6.27) | 6 | BUY IT MADE | vendor solders the outlet |
| 28 (48) | C13 inverter +, Powerpoles | 6 | BUY IT MADE | also saves the crimper, about CAD 35 |
| 28 (48) | C14 inverter −, Powerpoles | 6 | BUY IT MADE | vendor crimps it |
| 26 (42) | Label, colour-check, tug and beep 15 wires | 6.new | SIMPLIFY | only if all leads are bought labelled and tested: about 13 min. Twin: vendor's test report, tug and gate 11.19 stay |
| 26 (42) | Clear paint from 14 M4 threads in the body | 9.3 | SIMPLIFY | cordless driver: about 12 min. Twin: a screw runs through all 14 by hand. Press nuts don't fit (notes) |
| 26 (42) | Side bumpers and two wall earth joints | 9.9 | STAYS | the earth joints need angle and 0.4 N·m |
| 26 (42) | Bay: copper, three bolts, glue | 9.14 | STAYS | heads are out of reach later |
| 26 (45) | Inverter leads on the unit | 11.18 | STAYS | a swapped ring is a fire |
| 25 (42) | Board, five plugs, fan on deck 2 | 9.22 | STAYS | no shorter way found |
| 24 (40) | End plates: eight captive nuts | 9.6 | SIMPLIFY | one tape strip over each pair of windows instead of 16: about 6 min. SendCutSend doesn't drill or tap cut edges |
| 24 (42) | Splice C04 onto the contactor's own leads | 6.25 | STAYS | the leads belong to the contactor, so no vendor can do it without having it |
| 24 (42) | Stack into the shell, four hold-downs (two people) | 11.2 | STAYS | no shorter way found |
| 24 (40) | Ops's conditions: caps, films, sign, voltages | order.md | STAYS | condition for letting the cells wait in the shell |
| 22 (35) | Tape the tools | 2.5 | SIMPLIFY | heat-shrink over sockets and shafts instead of two taped layers: about 8 min. Twin: same look for gaps |
| 22 (36) | Kapton on the bar edges, cut-outs | 9.5 | SIMPLIFY | a 10 mm hole punch for the round cut-outs: about 8 min |
| 22 (38) | Join the shell, park the plates (two people) | 9.11 | STAYS | no shorter way found |
| 22 (36) | Both pack bars, tightened | 10.9 | STAYS | no shorter way found |
| 22 (38) | Ten cable ties | 11.22 | STAYS | they hold the leads clear in the drop |
| 21 (36) | C10 charger +, shared with C05 | 6 | BUY IT MADE | must come joined to C05 |
| 20 (36) | Deck 2 onto deck 1 (two people) | 11.11 | STAYS | no shorter way found |
| 20 (35) | Second landing on the tightened bars | order.md | STAYS | tightening can turn a bar |
| 20 (40) | Wall lining, towels, ribbons, pins, cut key | order.md | STAYS | no shorter way found |
| 19 (32) | SB175 contacts and housing | 9.17 | STAYS | Chris's outlet; can't be reached later |
| 18 (32) | Charger: set to 14.2 V | 8.1 | STAYS | protects the cells |
| 17 (30) | Contactor on the bay | 9.16 | STAYS | no shorter way found |
| 16 (28) | Rear plate: earth rings | 9.12 | STAYS | no shorter way found |
| 16 (28) | Bay onto deck 1 | 11.7 | STAYS | no shorter way found |
| 16 (32) | Antenna jack through the lid | 12.23 | STAYS | part of the Wi-Fi Chris asked for |
| 15 (24) | Signal plugs J4, J6, C05 and C04 readings | 11.20 | STAYS | no shorter way found |
| 14 (25) | Tick off the tools | 3.1 | STAYS | a missing tool ends the evening |
| 14 (25) | Front plate on half B (two people) | 9.10 | STAYS | no shorter way found |
| 14 (22) | Gate: eight voltages, four pairs | 10.7 | STAYS | no shorter way found |
| 14 (22) | Insulate the strap | 12.2 | STAYS | the insulation is the protection right behind the fuse |
| 14 (24) | Mains leads: right wire on right pin | 12.16 | STAYS | shock risk |
| 14 (24) | C11 relay to fuse | 6 | BUY IT MADE | vendor crimps it |
| 13 (25) | Charger relay | 11.12 | STAYS | no shorter way found |
| 10 (18) | C12 charger − | 6 | BUY IT MADE | vendor crimps it |
| 10 (18) | C03 earth reference | 6 | BUY IT MADE | vendor crimps it |

**25 smaller tasks, 3.1 h together (bad 5.3 h), all stay:** thread trial 12; charger leads 11; front-plate earth rings 10; double fuse block and shunt 10; work area 10; safety talk 10; relay test 9; shell gate 9; second inverter − lead 8; sockets 8; antenna cable 8; dry run of the bars 8; labels 7; marking bars and plates 7; fuse check 7; LED standoffs 6; fan direction 6; bay shake test 6; outlet leads 5; button and lid screws 5; outlet into the lid 5; film over the cells 5; C02's tags 5; contactor leads parked 4; spare positions 3.

## Features that cost this time: Chris's to drop, not cut here
Minutes in prep only, without leads, read from the tasks above. They can't simply be added up as savings, since dropping a feature also changes the design.

| Feature | Prep minutes | Tasks |
|---|---|---|
| Inverter and mains outlet | about 101 | 8.3, 9.21, 11.18, 12.11 |
| Charger inside, with its relay | about 99 | 8.1, 9.20, 11.17, 11.12, 8.7 |
| Antenna outside the lid | about 24 | 12.23, 11.21 |
| SB175 outlet | about 19 | 9.17 |
| LED board | about 6 | 9.7 |

The charger and inverter stay inside: that is settled.

## Not certain
- The lead times are the plan's minutes times 0.7 (bad case 1.2), the ratio the independent estimate showed in sections 9 and 10. Nobody re-estimated the leads one by one.
- **Correction:** part 2 counted the C04 splice twice. Making the leads is 6.2 h, not 6.6.
- A vendor-made Powerpole crimp on our 41-strand wire isn't confirmed ⚠️ (`harness` has asked it in the unsent email).

Table and totals: `prep.py`.
