# 6 Cables

At the end of this section every cable, C01 to C17, is made or checked, the lid's mains cables included. Nothing is soldered or crimped at the pack later. Before you start, count the DigiKey and Newark parcels (section 4) and have the tools of section 3 out. The work takes about 10 h 55 min: 3 h 25 min before README step 0, 5 h 50 min for the other cables and 1 h 40 min for the lid's mains cables. Nothing here is connected to a cell, so you can stop safely after any step except between crimping and pull testing.

**README n** in each step says when it has to be ready. The trial crimps come first because a bad crimp on a real cable costs a wire and a terminal, and some spares are down to one.

## The 17 cables

| Cable | Job | From | To | Wires | Who makes it | Fitted at README |
|---|---|---|---|---|---|---|
| C01 | Shunt signals | BMS J2 | shunt | 8 × 22 AWG | you have it | 14 |
| C02 | Board supply and pack taps | BMS J3 | 5191 top stud, 2151 inverter stud, shunt node A | 3 × 18 AWG | cable vendor | GND 7, LOAD+ 13, plug 14, B+ 15 |
| C03 | Earth reference for the insulation monitor | rear plate, -y nut | BMS hole H201 | 1 × 22 AWG | you | 0b and 9b |
| C04 | Contactor coil | BMS J4 | contactor's own leads | 2 × 22 AWG | cable vendor, you splice | plug 14; splice just before the power bay goes in |
| C05 | Charger relay coil, charger sense | BMS J6 | relay 86, 85, 30 | 3 × 22 AWG | cable vendor, you crimp the sense wire | 9a, plug 14 |
| C06 | Inverter on and off | BMS J7 | inverter CN301 | 2 × 22 AWG | cable vendor | 14 |
| C07 | Wake button | BMS J8 | button in the lid | 2 × 22 AWG | cable vendor | after J1, then 17 |
| C08 | LED board | BMS J5 | LED board J1 | 4 × 22 AWG | cable vendor | 14 |
| C09 | Fan | fan | inverter CN100 | 2, the fan's own | cable vendor | 10 |
| C10 | Charger + to relay | charger V+ | relay 30 | 1 × 10 AWG | you | 2, then 9a |
| C11 | Relay to charger fuse | relay 87 | 2151 charger stud (outer) | 1 × 10 AWG | you | 9a, then 12a |
| C12 | Charger - | charger V- | node B, bottom ring | 1 × 10 AWG | you | 2, then 12a |
| C13 | Inverter + | inverter, 2 red contacts | 2151 inverter stud (inner) | 2 × 10 AWG | you | 13 |
| C14 | Inverter - | inverter, 2 black contacts | node B top ring, and M4 screw in the - rail | 2 × 10 AWG | you | 12, then 13 |
| C15 | Mains in, 120 V | lid inlet, earth to the lid's earth stud | charger | 3 × 18 AWG | you | 2, then 17 |
| C16 | Mains out, 120 V | inverter CN500 | lid outlet | 3 × 18 AWG | cable vendor, you solder the outlet on | 17 |
| C17 | Earth leads | lid's earth stud, walls, plates | see the cut list | 6 × 18 AWG | you | 0, 0b, then 17 |

<!-- src: lanes/pcb/cables/sheets/C01..C17.pdf rev AH; fitting steps versions/v17-option-d/README.md steps 0 to 17 -->

"+y", "-y" and so on are the directions used in sections 9 and 11. Node A is the cell side of the shunt, node B the load side.

![Which cable goes where in the pack](fig/06_cable_map.png)

## Cut list

Lengths are finished lengths between the two datums. **Cut 10 mm longer than the finished length**, make end A, lay end A's datum on the zero of a steel rule, then trim end B. <!-- src: sheets C10 to C14: cut long, crimp end A, lay against the datum, trim, crimp end B; the +10 is the top of the sheet tolerance, own advice -->

| Cable | Wire | Colour | Finished, mm | Measured from | To | Cut, mm |
|---|---|---|---|---|---|---|
| C03 | 22 AWG | green/yellow | 140 +10/-0 | ring hole centre | ring hole centre | 150 |
| C10 | 10 AWG | red | 130 +10/-0 | stripped tip | push-on tip | 140 |
| C11 | 10 AWG | red | 390 +10/-0 | push-on tip | ring hole centre | 400 |
| C12 | 10 AWG | black | 280 +10/-0 | stripped tip | ring hole centre | 290 |
| C13 LOWER | 10 AWG | red | 340 +10/-0 | housing front face | ring hole centre | 350 |
| C13 UPPER | 10 AWG | red | 280 +10/-0 | housing front face | ring hole centre | 290 |
| C14 LOWER | 10 AWG | black | 170 +10/-0 | housing front face | ring hole centre | 180 |
| C14 UPPER | 10 AWG | black | 290 +10/-0 | housing front face | ring hole centre | 300 |
| C15 L | 18 AWG | black | 350 +10/-0 | stripped tip | inlet lug hole | 360 |
| C15 N | 18 AWG | white | 350 +10/-0 | stripped tip | inlet lug hole | 360 |
| C15 earth | 18 AWG | green/yellow | 460 +10/-0 | stripped tip | ring hole centre | 470 |
| C17 chassis lead | 18 AWG | green/yellow | 400 +10/-0 | ring hole centre | ring hole centre | 410 |
| C17 outlet earth | 18 AWG | green/yellow | 130 +10/-0 | ring hole centre | stripped tip | 140 |
| C17 inlet earth | 18 AWG | green/yellow | 130 +10/-0 | ring hole centre | stripped tip | 140 |
| C17 body B front | 18 AWG | green/yellow | 125 +5/-0 | M3 ring hole centre | M4 ring hole centre | 135 |
| C17 body A rear | 18 AWG | green/yellow | 120 +10/-0 | ring hole centre | ring hole centre | 130 |
| C17 body B rear | 18 AWG | green/yellow | 120 +10/-0 | ring hole centre | ring hole centre | 130 |

<!-- src: sheets C03, C10 to C15, C17 rev AH, Length column; the lid's four earth leads (400, 130, 130, 460): versions/v17-option-d/README.md steps 0 and 17, docs/harnesses.md, newer than sheet C17 rev AH -->

**Trimming to a ring:** lay the loose ring on the rule with its hole centre 5 mm past the finished length (2 mm past for body B front). Mark the wire where the inner end of the barrel's conductor part sits, and cut there. That lands in the middle of the tolerance.

### Wire and terminals: used against bought

| Item | In the cables | For trials | Bought | Left over |
|---|---|---|---|---|
| 10 AWG red 1332-10-004 | 1180 mm | 400 mm | 2134 mm (7 ft) | 554 mm |
| 10 AWG black 1332-10-001 | 770 mm | 400 mm | 1524 mm (5 ft) | 354 mm |
| 18 AWG green/yellow 3135-18 | 1555 mm | 150 mm | 2743 mm (9 ft) | 1038 mm |
| 18 AWG black 1015-18-001 | 360 mm | 0 | 914 mm (3 ft) | 554 mm |
| 18 AWG white 1015-18-002 | 360 mm | 0 | 914 mm (3 ft) | 554 mm |
| 22 AWG green/yellow 11047-22 | 150 mm | 450 mm | 914 mm (3 ft) | 314 mm |
| Ring M3 PN18-6R-C | 7 | 2 | 11 | 2 |
| Ring M4 PN18-8R-C | 6 | 1 | 10 | 3 |
| Ring M8 PN10-56R-D | 5 | 3 | 9 | **1** |
| Ring M4 PN10-8R-L | 1 | 1 | 3 | **1** |
| Push-on DNF10-250FIB-D | 2 | 3 | 8 | 3 |
| Powerpole contact 261G2-LPBK | 4 | 1 | 7 | 2 |
| Powerpole housings, red and black | 2 and 2 | 0 | 3 and 3 | 1 and 1 |
| Solder sleeve CWT-9002 | 2 | 1 | 10 | 7 |
| Heat-shrink Q5-3X-3/8 | 180 mm | 40 mm | 1219 mm (4 ft) | 999 mm |
| Heat-shrink Q5-3X-1/4 | 36 mm | 0 | 1219 mm (4 ft) | 1183 mm |
| Heat-shrink Q2-F3X-1/4 | 30 mm | 0 | 1219 mm (4 ft) | 1189 mm |

<!-- src: bought: docs/build-plan/parts.csv; used: sum of the Cut column above; trials: steps 6.2 to 6.5, sleeve 6.25 -->

What is left covers remaking the longest wire of each colour once.

## How to crimp, read a crimp and pull it

- **Red nest** for the red rings (PN18-6R-C, PN18-8R-C), 22 to 18 AWG. **Yellow nest** for the yellow rings and push-ons (PN10-56R-D, PN10-8R-L, DNF10-250FIB-D), 12 to 10 AWG. <!-- src: home-build-buy-list.md Tools -->
- ⚠️ Panduit lists only its own tools for these terminals. Whether your red, blue and yellow crimper makes a good crimp on them is not known. The trial crimps answer that. <!-- src: home-build-buy-list.md Tools; sheets C10, C11 -->
- **Good:** all strands in the barrel, their ends just showing at the front of it, insulation pushed into the sleeve's funnel, the dent in the middle of the barrel, the sleeve not split.
- **Bad:** a strand outside or cut, bare wire behind the sleeve, the dent on the funnel or the tongue, a cracked sleeve, a wire that turns in the barrel. Never squeeze a bad crimp a second time. Cut it off.
- **No solder in or before a crimp or under a screw clamp.** <!-- src: sheets C05, C10, C15 -->

| Pull | Real weight | How |
|---|---|---|
| 20 N for 10 s | 2.1 kg | full 2 L bottle plus a little water in a bag |
| 36 N and 40 N for 10 s | 4.1 kg | full 4 L jug; weigh it with the jug |
| 356 N | 36.5 kg on the scale | bow scale with peak hold. For the Powerpole contacts this figure is **borrowed** from the push-on ⚠️ |

<!-- src: sheets C03, C10, C15, C17; home-build-buy-list.md Tools; 356 / 9.81 = 36.3 kg, so 36.5 on the scale -->

**For the weights:** clamp the terminal by its tongue between wood in the vice, let the wire hang straight down, tie the weight to the wire and lower it slowly over a box. **For 356 N:** glasses on, sample level, terminal in the vice, scale hooked to the other end through an M8 bolt. Sit with your feet braced and pull steadily in line with the wire. Don't stand behind it leaning back: it can let go at once.

**Labels:** write the text on paper, fold it round the wire 30 mm from each end and wrap it once with clear or Kapton tape. The text is given in each step.

**Continuity:** touch the meter's probes together first and subtract that reading. A crimped lead must then read 0.1 Ω or less. <!-- src: sheets C03, C17 -->

# Trial crimps

### 6.1 Check the wire and the terminals before cutting
*README before 0 · 30 min · live: nothing*

**Why:** the clearances at the fuse block and the fit of C10's push-on were worked out from listed sizes, not from measured parts.

**Have ready**
- [W15] ×1 22 AWG green/yellow, 11047-22, 3 ft (DigiKey)
- [W16a] ×1 18 AWG black, 1015-18-001, 3 ft (DigiKey)
- [W16b] ×1 18 AWG white, 1015-18-002, 3 ft (DigiKey)
- [W17] ×1 18 AWG green/yellow silicone, 3135-18, 9 ft (DigiKey)
- [W18] ×1 10 AWG red, 1332-10-004, 7 ft (DigiKey)
- [W19] ×1 10 AWG black, 1332-10-001, 5 ft (DigiKey)
- [W12] ×1 heat-shrink Q5-3X-1/4, glue-lined, 4 ft (DigiKey)
- [W13] ×1 heat-shrink Q5-3X-3/8, glue-lined, 4 ft (DigiKey)
- [W14] ×1 heat-shrink Q2-F3X-1/4, thin wall, 4 ft (DigiKey)
- one ring PN10-56R-D, one ring PN10-8R-L, one M4 screw, one Powerpole contact and one housing of each colour, to measure only
- the inverter, unpowered

**Tools:** calipers, tape measure, sharp side cutters, wire stripper for 10 to 22 AWG

1. Measure each wire's length against the table above.
2. Measure the 10 AWG wire over its insulation, red and black, at three places. The listing says 3.68 mm. <!-- src: sheet C10; ⚠️ listed value -->
3. Measure the PN10-56R-D: the sleeve's outside diameter, and the distance from the hole centre to where the sleeve starts.
4. Measure the PN10-8R-L the same way, and how far bare metal reaches from its hole centre. Put the M4 screw through it.
5. Push a loose housing of each colour onto the inverter's red and black contacts, then take them off.
6. Practise stripping 10 AWG on an end you will use for a trial. No strand may be nicked.

**Check:** 10 AWG insulation 3.05 to 4.0 mm. Both yellow rings: sleeve at most 9.5 mm outside, starting about 9.5 mm from the hole centre. PN10-8R-L: hole 4.3 ±0.3 mm, bare metal at most about 13 mm from the hole centre. Housings push on and grip. <!-- src: sheets C10, C13, C14; home-build-buy-list.md; lanes/harness/HANDOFF.md -->
**If it's wrong:** a short wire: compare with the cut list and reorder that wire only. A housing that doesn't fit: check that it is the 1327 series and that you are on the DC end.
**Stop if:** the 10 AWG is over 4.0 mm (no room for the thin wire in C10's push-on), or a yellow ring is bigger than the limits. The spacing at the fuse block was checked with those sizes. Cut nothing until it is settled.

### 6.1a Measure the relay's tabs before any push-on is crimped
*README before 0 · 10 min · live: nothing*

**Why:** all the push-ons, yours and the vendor's, are made for one tab size. TE's drawing gives that size, but nobody has measured your relay.

**Have ready**
- the charger relay, TE V23134-B1052-C642 (from section 4)
- one loose push-on DNF10-250FIB-D, to try only

**Tools:** calipers

1. Read the number on the relay: V23134-B1052-C642.
2. Turn the pins toward you and read the numbers moulded beside them: 30, 85, 86, 87. Position 87a is empty on this version.
3. Measure width and thickness of each tab, in the flat part, not at the pointed tip.
4. Push the loose DNF10-250FIB-D on tab 30, then on 87. Pull it off by hand.

| Tab | Push-on | Tab size it needs | TE's drawing | Your reading |
|---|---|---|---|---|
| 30 | DNF10-250FIB-D, yellow, C10 with C05 white | 6.3 × 0.8 mm | 6.3 ±0.1 × 0.8 ±0.05 mm | ____ × ____ |
| 87 | DNF10-250FIB-D, yellow, C11 | 6.3 × 0.8 mm | same | ____ × ____ |
| 86 | DNF18-250FIB-M, red, C05 red | 6.3 × 0.8 mm | same | ____ × ____ |
| 85 | DNF18-250FIB-M, red, C05 blue | 6.3 × 0.8 mm | same | ____ × ____ |

<!-- src: TE Power Relay F4 datasheet Rev 0217 p. 3 dimension drawing (QC terminals), read as an image 24 Dec; push-ons: Panduit A41196 rev 20, tab 0.250 x 0.032 in -->

**Check:** all four tabs 6.2 to 6.4 mm wide and 0.75 to 0.85 mm thick. The push-on goes on with a firm push, sits square and doesn't wobble.
**If it's wrong:** one tab bent: straighten it gently with flat pliers and measure again. The push-on is loose on a tab of the right size: try a second one.
**Stop if:** a tab is another size, for example 4.8 mm wide. It is the wrong relay. Crimp no push-on, and don't squeeze one to fit: a loose push-on at 20 A gets hot. Exchange the relay. If the relay must stay, C10, C11 and C05 all need other push-ons, and the vendor has to know before C05 is made.

![The relay from the pin side with 30, 85, 86 and 87 marked](fig/06_relay_pins.png)

### 6.2 Trial crimp: red rings
*README before 0 · 20 min · live: nothing*

**Why:** the 13 red rings of the pack are its earth joints. Once the cells are in, a bad one at a wall means taking the pack apart.

**Have ready**
- two rings PN18-6R-C and one ring PN18-8R-C, from the spares
- 22 AWG and 18 AWG green/yellow wire (from 6.1)

**Tools:** crimper, red nest; stripper; vice; 4 L jug; meter

1. Cut 150 mm of 22 AWG and 150 mm of 18 AWG.
2. Strip one end of each to **6 mm** (5.6 to 6.4). <!-- src: sheets C03, C17 -->
3. Crimp a PN18-6R-C on each, red nest.
4. Strip the free end of the 18 AWG to 6 mm and crimp the PN18-8R-C on it.
5. Look at all three against "good" and "bad" above.
6. Hang 2.1 kg on each for 10 s, then 4.1 kg for 10 s.

**Check:** nothing moves at 2.1 kg, which is the 20 N the cable has to hold. 4.1 kg is margin. The 18 AWG lead reads 0.1 Ω or less ring to ring. <!-- src: sheets C03, C17, 20 N per ring -->
**If it's wrong:** pulls out clean: wrong nest, or the wire wasn't fully in. Breaks at the barrel: strands nicked, or the nest is too tight. Change one thing and repeat with one spare ring.
**Stop if:** a second try also moves at 2.1 kg. The crimper doesn't suit these rings, so make no real cable with it.

### 6.3 Dry trial: four red rings on one M4 stud
*README before 0 · 10 min · live: nothing*

**Why:** four rings share the lid's one earth stud, and their sleeves are thicker than their tongues. The order and the directions come from the 3D model. ⚠️ The stack was never tried with real parts, so try it here with loose rings, not beside the open pack.

**Have ready**
- four loose rings PN18-8R-C, to try only: they go back in the bag for 6.7 to 6.28
- one conical washer DIN 6796 M4 and one thin nut M4, ISO 4035, to try only
- the lid if it is here, else an M4 screw at least 12 mm long, standing on its head
- a piece of card about 80 × 80 mm

**Tools:** protractor, pen, calipers

1. Punch a 4 mm hole in the middle of the card. Draw a line from it to one edge and write **FRONT** there.
2. Clockwise from that line, draw four more lines and write on them: **69° INLET**, **121° CHASSIS**, **238° OUTLET**, **291° CHARGER**. That is the view onto the lid's inside, so on a clock with the front at 12 they point to about 2:20, 4:00, 7:55 and 9:40. <!-- src: README step 17, angles from +x toward +y; seen from inside the lid they run clockwise -->
3. Put the card over the stud, FRONT toward the lid's front edge.
4. Put the rings on in this order: **outlet, inlet, charger, chassis**. Each sleeve points along its line, within 5°.
5. Look from the side: the four tongues lie flat on each other and no two sleeves touch.
6. On the lid's stud only: take the card out, put the rings back the same way, then the washer with its hollow side to the rings and the nut, finger-tight. Measure the thread standing past the nut: `reading ____` mm.
7. Take everything off again. Keep the card for 12.14.

**Check:** the sleeves are clear of each other, the tongues lie flat, and on the lid's stud about 2.5 mm of thread stands past the nut. ⚠️ Calculated: 2.48 mm in the worst case. <!-- src: README step 17; docs/hardware-bom.md S17, S18 -->
**If it's wrong:** two sleeves touch: turn both a few degrees away from each other and draw the new lines on the card.
**Stop if:** the tongues can't lie flat, or the nut isn't filled with thread. Then the lid's earth joint needs a new design. Ask before you crimp 6.10, 6.27 and 6.28.

### 6.4 Trial crimp: C10's push-on with two wires, twice
*README before 0 · 45 min · live: nothing*

**Why:** Panduit allows only equal pairs of 14, 16 or 18 AWG in this push-on. Our 10 AWG with a folded 22 AWG is outside that ⚠️, so two samples have to prove it. The thin wire is folded because a yellow nest barely grips a single 22 AWG. <!-- src: sheet C10, Panduit A41196 note 6 -->

**Have ready**
- two push-ons DNF10-250FIB-D and two rings PN10-56R-D, from the spares
- red 10 AWG and 22 AWG green/yellow (from 6.1)
- heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** crimper, yellow nest; stripper; vice; bow scale; M8 bolt; 4 L jug; heat gun

1. Cut two red pieces of 200 mm and two 22 AWG pieces of 150 mm.
2. Strip one end of each red piece to **7.1 mm** (up to 7.9). Crimp a PN10-56R-D on it, yellow nest. <!-- src: sheet C11, strip 7.1 +0.8/-0 -->
3. Strip the other end of each red piece to **9.5 mm**. <!-- src: sheet C10 -->
4. Strip one end of each 22 AWG piece to **19 to 20 mm**. Fold the bare strands back on themselves, so the bare part is 9.5 mm long and double. <!-- src: sheets C05, C10 -->
5. Slide 20 mm of heat-shrink over both wires and push it back out of the way.
6. Lay the fold along the 10 AWG strands and twist the two together lightly.
7. Push everything into the push-on, all strands inside, both insulations in the funnel. Crimp in the yellow nest.
8. Make the second sample the same way.
9. Hang 4.1 kg on the thin wire of each sample for 10 s.
10. Clamp the push-on in the vice by its metal, hook the scale to the ring, and pull each red wire to **36.5 kg**.

**Check:** on both samples the thin wire holds 36 N and the red wire holds 356 N. The two PN10-56R-D crimps are proven by the same pull. <!-- src: sheet C10, IPC/WHMA-A-620 Table 19-1 class 2 -->
**If it's wrong:** the thin wire slips: the fold wasn't inside the barrel, or stood on one side. The red wire slips: strands left outside, or the nest is too loose. Cut the push-on off, shorten the wire and use the last spare push-ons. The ring end can stay.
**Stop if:** either wire fails on both samples. Don't make C10. The thin wire tells the board the charger has mains, so it needs another way onto relay pin 30.

### 6.5 Trial crimp: single 10 AWG push-on, Powerpole contact, small yellow ring
*README before 0 · 40 min · live: nothing*

**Why:** these carry the charger's 20 A and the inverter's current, and a crimp that slips or touches badly heats up. <!-- src: home-build-buy-list.md, 20 A; sheet C13 -->

**Have ready**
- one push-on DNF10-250FIB-D, one ring PN10-56R-D, one ring PN10-8R-L and one contact 261G2-LPBK, from the spares
- black 10 AWG (from 6.1)

**Tools:** crimper, yellow nest; Powerpole crimper (**not ordered yet**, see below); stripper; calipers; vice; bow scale; M8 bolt and M4 screw; bench supply set up as in 3.5; meter

**The Powerpole crimper** needs a die for the open-barrel 45 A contact 261G2-LPBK on 10 AWG wire. Its jaw curls the two wings of the contact into the strands. The red, blue and yellow crimper can't do that. Anderson names its own 1309G3 or 1309G8. The two cheaper ones we priced, iCrimp (CAD 34.99) and Powerwerx TRIcrimp (CAD 74.99), are not proven ⚠️; this step is their test. Without the tool, C13 and C14 can't be made. <!-- src: Anderson DS-PP15/45 rev C4.3 wire range and tooling tables; docs/orders-2026-12-24/other-shops.md -->

1. Cut two black pieces of 200 mm.
2. Piece 1: strip 9.5 mm, crimp the DNF10-250FIB-D. Other end: strip 7.1 mm, crimp the PN10-56R-D.
3. Piece 2: measure the length of the 261G2-LPBK's open barrel and strip to that depth. ⚠️ Anderson publishes no strip length. Write yours down here: ____ mm. <!-- src: sheets C13, C14 -->
4. Lay the wire in the open barrel, wings up, and crimp with the Powerpole tool. Good: both wings are curled down into the strands, no strand is outside, and the contact is straight and slides into the housing.
5. Other end of piece 2: strip 7.1 mm, crimp the PN10-8R-L, yellow nest.
6. Push the contact into a loose housing. It has to snap over the spring. Take it out again by pressing the spring down with a thin blade. Then, with the inverter off and nothing on its wires, push an empty red housing onto a red contact pair of the inverter and an empty black one onto a black: each goes on without force. MEAN WELL names these housings, but nobody has tried them yet. Doesn't fit: stop, and don't make or order C13 and C14. <!-- src: NTS-400P-SPEC 2026-03-26 p. 6: mating housing 1327 or equivalent; harness 1936 -->
7. Measure how well the Powerpole crimp conducts, before you pull it. <!-- src: harness 1931: strands coarser than Anderson's class K can hold the pull and still make a poor contact -->
   - On piece 2, cut away two 5 mm rings of insulation, without nicking a strand. Their middles are 50 mm and 100 mm behind the contact's wings.
   - Supply off. Clip one lead to the front of the contact and the other to the ring. Supply on, **10 A**.
   - Reading A: from the contact's metal just in front of the wings to the first window. `____ mV`
   - Reading B: from the first window to the second. That is 50 mm of plain wire, about 1.6 mV. `____ mV` <!-- calc: 3.28 mohm/m x 0.05 m x 10 A = 1.64 mV -->
   - Supply off.
8. Pull both pieces to **36.5 kg**.

**Check:** A is at most **1 mV** more than B. ⚠️ That limit is ours: it means 0.1 mΩ, about 0.04 W in the crimp at 20.5 A, as much as 30 mm of the wire itself makes. <!-- calc: 1 mV / 10 A = 0.1 mohm; x 20.5^2 = 0.042 W; wire 3.28 mohm/m x 20.5^2 = 1.38 W/m, so 30 mm --> Both pieces hold 356 N. The contact snaps in and stays when you tug. ⚠️ For the Powerpole contact the 356 N is **borrowed** from the 10 AWG push-on. The drawing asks for a pull test and gives no force, and we have no figure from Anderson. <!-- src: sheet C10, Table 19-1, 10 AWG; sheet C13 asks for a pull test on a sample and gives no force, so the same figure is used -->
**If it's wrong:** the contact won't snap: the crimp is too wide or bent. Straighten it, or remake with a spare contact. Two are left after this one.
**Stop if:** the Powerpole crimp slips below 36.5 kg (the borrowed figure), or A stays more than 1 mV above B on a second sample. Our wire has thicker strands than Anderson names for this contact, so this sample decides whether it can be used. <!-- src: Anderson DS-PP15/45 rev C4.3 p. 1: class K or smaller; CNC Tech 1332-10 is 41 x 26 AWG, harness 1929 --> C13 and C14 carry about 41 A between the two wires of each pole, so don't build them with that tool. <!-- src: sheet C13, total 41 A --> Then a cable shop has to make both, or a whole spool of finer wire is needed (from CAD 258), and either takes days. So do this sample as soon as the wire and the tool are here, never on the build night. <!-- src: harness 1931, 1933 -->

# Before README step 0

### 6.6 C03: earth reference lead
*README 0b · 15 min · live: nothing*

**Why:** the board measures leakage from the pack to the metal shell through this wire. Broken, it can't see a wire that has rubbed through. <!-- src: docs/harness-pinouts/harness-pinouts.md C03 -->

**Have ready**
- [W1] ×2 ring M3, red, PN18-6R-C (DigiKey)
- 22 AWG green/yellow (from 6.1)

**Tools:** crimper, red nest; stripper; rule; 2 L bottle; meter

1. Cut 150 mm. Strip one end to 6 mm and crimp a ring, red nest.
2. Lay the hole centre on zero, trim end B for **140 mm** (+10/-0) hole to hole. <!-- src: sheet C03 -->
3. Put the label on now, before the second ring: **CHASSIS H201**, at both ends.
4. Strip 6 mm and crimp the second ring, its flat side facing the same way as the first.
5. Hang 2.1 kg on each ring for 10 s.

**Check:** 140 to 150 mm hole to hole. Ring to ring 0.1 Ω or less. Nothing moves at 20 N. <!-- src: sheet C03 -->
**If it's wrong:** make a new one. The wire left over is enough for two more.

One end goes under the screw in the BMS hole H201, never in a plug. The plug beside it, J3, carries pack voltage. <!-- src: sheet C03 note -->

### 6.7 C17, stage 1: three earth leads for the walls and plates
*README 0 and 0b · 30 min · live: nothing*

**Why:** the shell parts are powder coated, so they don't earth each other by touching. These leads do it, and trip the wall breaker if mains reaches the shell. <!-- src: docs/v16-decisions.md D58 -->

**Have ready**
- [W1] ×5 ring M3, red, PN18-6R-C (DigiKey)
- [W2] ×1 ring M4, red, PN18-8R-C (DigiKey)
- 18 AWG green/yellow (from 6.1)

**Tools:** crimper, red nest; stripper; rule; 2 L bottle; meter

1. Cut 135 mm for body B front, and two pieces of 130 mm for body A rear and body B rear.
2. Strip one end of each to 6 mm and crimp a PN18-6R-C, red nest.
3. Body B front: trim for **125 mm** (+5/-0), strip 6 mm and crimp the **PN18-8R-C**. This is the only one of the three with an M4 ring. <!-- src: sheet C17 -->
4. Body A rear and body B rear: trim each for **120 mm** (+10/-0), strip 6 mm and crimp a PN18-6R-C.
5. Label both ends: **PE BODY B FRONT**, **PE BODY A REAR**, **PE BODY B REAR**.
6. Hang 2.1 kg on every ring for 10 s.

**Check:** 125 to 130 mm, and 120 to 130 mm twice. Each reads 0.1 Ω or less. All six rings hold 20 N.
**If it's wrong:** remake the lead now. Once the cells are in, a wall joint can only be reached by taking the pack apart to README step 0. <!-- src: README step 16 -->

When you fit them: bend no tighter than 9 mm radius and never inside a sleeve. A bend may start 18.5 mm from an M3 hole and 19.3 mm from an M4 hole. <!-- src: README step 17 (9 mm mandrel); docs/harnesses.md 3b sleeve ends -->

### 6.8 C17, stage 1: chassis lead, a ring on both ends
*README 0 · 15 min · live: nothing*

**Why:** it is the only earth between lid and body. The front ring has to be on before the plate is closed in. The lid ring goes on now too, so nothing is crimped at the open pack later. <!-- src: README steps 0 and 17 -->

**Have ready**
- [W2] ×2 ring M4, red, PN18-8R-C (DigiKey)
- 18 AWG green/yellow (from 6.1)

**Tools:** crimper, red nest; stripper; rule; 2 L bottle; 4 L jug; meter

1. Cut **410 mm**. Strip one end to 6 mm and crimp a PN18-8R-C, red nest.
2. Lay the hole centre on zero and trim end B for **400 mm** (+10/-0) hole to hole. <!-- src: README step 0; docs/harnesses.md -->
3. Label both ends **PE CHASSIS LEAD**, before the second ring.
4. Strip 6 mm and crimp the second ring.
5. Hang 2.1 kg on the front ring for 10 s, and 4.1 kg on the lid ring for 10 s. <!-- src: sheet C17: 20 N per ring, 40 N per lead at the lid stud -->
6. Coil the lid end and put Kapton round its ring. It stays coiled and taped to the front plate until the lid.

**Check:** 400 to 410 mm hole to hole. Ring to ring 0.1 Ω or less. Nothing moves at 20 N, nor at 40 N on the lid ring.
**If it's wrong:** cut a new 410 mm. There is one spare ring. This is the only earth lead between lid and body, and it is longer than the straight way on purpose, so it goes taut last. Don't use a short one. <!-- src: sheet C17 -->

# At the bench

### 6.9 C15: the charger end of the mains lead
*README 0a · 50 min · live: 500 V DC from the insulation tester between the tied L and N and the earth wire, during instruction 10 only*

**Why:** this end goes into the charger at README step 2 and stays there for good, so it is made and tested first. The inlet goes on the other end in 6.26, still at the bench. <!-- src: README steps 0a and 2 -->

**Have ready**
- [W11] ×1 C13 plug, right angle, ACPWRC-C13LR (DigiKey)
- 18 AWG black, white and green/yellow (from 6.1)
- heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** stripper; screwdriver for the plug; heat gun; rule; 2 L bottle; meter; 500 V DC insulation tester that reads at least 100 MΩ (not ordered yet)

1. Cut 360 mm black, 360 mm white, 470 mm green/yellow.
2. Slide the plug's cover and cord clamp over the three wires, in the order they sit on the plug.
3. Slide on 40 mm of Q5-3X-3/8. <!-- src: sheet C15 -->
4. Strip one end of each to about 8 mm. ⚠️ L-com gives no strip length: all strands must be under the clamp and none outside. Don't tin. <!-- src: sheet C15 -->
5. Go by the letters moulded beside the plug's screws: black to **L**, white to **N**, green/yellow to the **earth** screw. Hand-tight. ⚠️ L-com gives no torque.
6. Hang 2.1 kg on each wire for 10 s.
7. Set the cord to leave sideways. In the charger it has to point at the +y wall. Try it on the charger, unplugged from everything, before you close the cover. <!-- src: sheet C15; README step 2 -->
8. Move the heat-shrink under the cord clamp, so its end is 3 mm or less outside the cord hole. Shrink it, close the clamp and the cover, and hang 2.1 kg on the jacket for 10 s. <!-- src: sheet C15 -->
9. Measure continuity from each slot to all three wires.
10. Twist the free black and white ends together and clip the tester's + lead on them, the - lead on green/yellow. Lay the cable on dry wood, hands off, and test at **500 V DC**. **Never test between L and N.** Let the tester discharge before you touch the ends.
11. Label both ends **A1 AC IN 120V**. Measure from the stripped tips and mark black and white at **350 mm** and green/yellow at **460 mm** with a pen. 6.26 and 6.28 trim to these marks. Put Kapton over each bare end, one by one, and coil them.

**Check:** each slot reads 0.1 Ω or less to its own wire and open to the other two. L and N together to earth: 100 MΩ or more. From the stripped tips, L and N are at least 350 mm and earth at least 460 mm. <!-- src: sheet C15; README step 0a -->
**If it's wrong:** a slot goes to the wrong wire: open the plug and swap it. Under 100 MΩ: look for a stray strand under the clamp or a cut in the insulation, dry it and test again.
**Stop if:** the plug has no L and N letters, or the insulation stays under 100 MΩ. Don't put it in the charger.

![C13 plug, wired, with the jacket under the cord clamp](fig/06_c15_plug.png)

### 6.10 C17, stage 2: earth lead on the inlet
*README 0a, needed at 17 · 25 min · live: nothing*

**Why:** this lead earths the inlet's middle pin, so everything on the lid's earth stud depends on it. Its ring goes on first, because a crimp can be weighed best before the inlet hangs on the wire.

**Have ready**
- [W2] ×1 ring M4, red, PN18-8R-C (DigiKey)
- the mains inlet, Schurter 3-144-633 (from section 4)
- 18 AWG green/yellow (from 6.1)
- heat-shrink Q5-3X-1/4 (from 6.1)

**Tools:** crimper, red nest; soldering iron and solder; stripper; rule; calipers; heat gun; 2 L bottle; 4 L jug; meter

1. Find the inlet's earth lug by continuity to its middle earth pin.
2. Measure the hole in the lug. ⚠️ Schurter doesn't give its size. <!-- src: sheets C15, C17 -->
3. Cut 140 mm. Strip one end to 6 mm and crimp the PN18-8R-C, red nest. Hang 4.1 kg on it for 10 s. <!-- src: sheet C17, 40 N per lead at the lid stud -->
4. Lay the hole centre on zero and trim the other end for **130 mm** (+10/-0) to the wire's tip. <!-- src: README step 17; docs/harnesses.md -->
5. Strip that end to **6 mm** and twist it. Label the lead **PE INLET**. Slide on **12 mm** of Q5-3X-1/4. <!-- src: sheet C17 -->
6. Hole 1.5 mm or bigger: hook the strands through it. Smaller: wrap them at least half a turn round the lug. <!-- src: sheet C15 -->
7. Solder. The strands should show through a smooth, shiny fillet. The insulation ends 2 mm or less from the joint.
8. Let it cool. Hang 2.1 kg on it for 10 s.
9. Slide the boot over lug, joint and at least 5 mm of insulation, and shrink it.

**Check:** earth pin to ring 0.1 Ω or less, open to the L and N lugs. The crimp holds 40 N, the solder joint 20 N. 130 to 140 mm from the ring's hole centre to the tip before soldering. <!-- src: sheet C17 -->
**If it's wrong:** a bad solder joint: cut the boot, unsolder, clean the lug and use a new 140 mm piece. That needs a new ring, and there is one spare for the six.

### 6.11 C13: inverter plus, two red wires
*README 13 · 40 min · live: nothing*

**Why:** there are two wires because the inverter has two + contacts, each with its own 40 A fuse inside. One wire alone would put the full 41 A through one of them. <!-- src: sheet C13 -->

**Have ready**
- [W7] ×2 Powerpole housing, red, 1327 (DigiKey)
- [W9] ×2 Powerpole contact 45 A, 261G2-LPBK (DigiKey)
- [W4] ×2 ring M8, yellow, PN10-56R-D (DigiKey)
- red 10 AWG, heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** Powerpole crimper (not ordered yet, 6.5); crimper, yellow nest; stripper; rule; heat gun; 2 L bottle; meter

1. Cut 350 mm (LOWER) and 290 mm (UPPER). Label both ends of each at once: **P3 INV+ LOWER** and **P3 INV+ UPPER**.
2. Strip one end of each to your barrel depth from 6.5 and crimp the contact.
3. Push each contact into a red housing, right way up, until it snaps over the spring. Tug it.
4. Lay the housing's front face on zero. Trim LOWER for **340 mm** and UPPER for **280 mm** (+10/-0) to the ring's hole centre. <!-- src: sheet C13 -->
5. Slide **20 mm** of heat-shrink on each wire. It can't pass the ring later. <!-- src: sheet C13 -->
6. Strip 7.1 mm and crimp a PN10-56R-D, yellow nest.
7. Hang 2.1 kg on each end for 10 s.
8. Shrink the sleeve over the ring's barrel.

**Check:** LOWER 340 to 350 mm, UPPER 280 to 290 mm. Contact to ring 0.1 Ω or less. The contact doesn't push back out of the housing.
**If it's wrong:** the contact slides back: it isn't over the spring, so push it in again. A bad ring crimp: there is one spare ring, and enough red wire for one remake.

**Right way round:** red housings go only on the red contacts, LOWER on the lower one. Red and black housings have the same shape, so nothing but the colour stops you. Reversed, the inverter's internal fuses blow, and its manual says reverse polarity damages it. The check before power is in section 12. <!-- src: sheet C13; Anderson DS-PP15/45 rev C4.3 (standard housings, one open interface); MEAN WELL NTS-400P-SPEC and NTS/NTU manual ver 12 -->

![C13 and C14 on the inverter's red and black contacts, lower and upper](fig/06_c13_c14_inverter.png)

### 6.12 C14: inverter minus, two black wires with different rings
*README 12 and 13 · 40 min · live: nothing*

**Why:** both wires are needed for the same reason as in 6.11. They get different rings because the second one has its own small screw in the - rail.

**Have ready**
- [W8] ×2 Powerpole housing, black, 1327G6 (DigiKey)
- [W9] ×2 Powerpole contact 45 A, 261G2-LPBK (DigiKey)
- [W4] ×1 ring M8, yellow, PN10-56R-D (DigiKey)
- [W20] ×1 ring M4, yellow, PN10-8R-L (DigiKey)
- black 10 AWG, heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** as 6.11

1. Cut 180 mm (LOWER) and 300 mm (UPPER). Label both ends of each: **P4 INV- LOWER** and **P4 INV- UPPER**.
2. Crimp the contacts and snap them into the black housings, as in 6.11.
3. Trim LOWER for **170 mm** and UPPER for **290 mm** (+10/-0), housing front face to hole centre. <!-- src: sheet C14 -->
4. Slide 20 mm of heat-shrink on each wire.
5. Strip 7.1 mm. LOWER gets the **M8** ring PN10-56R-D. UPPER gets the **M4** ring PN10-8R-L. Yellow nest for both.
6. Hang 2.1 kg on each end for 10 s, then shrink the sleeves over the barrels.

**Right way round:** black housings go only on the black contacts, LOWER on the lower one.

**Check:** LOWER 170 to 180 mm with the big ring, UPPER 290 to 300 mm with the small ring. Contact to ring 0.1 Ω or less.
**If it's wrong:** rings swapped: cut the ring off UPPER and shorten that wire into the new LOWER, then make a new UPPER from 300 mm of the wire left over. That uses the one spare of each ring. Change the labels too.

### 6.13 C12: charger minus
*README 2 and 12a · 15 min · live: nothing*

**Why:** the charger's screw clamp takes bare strands. Solder flows slowly under a screw, so a tinned end works loose. <!-- src: sheet C12 -->

**Have ready**
- [W4] ×1 ring M8, yellow, PN10-56R-D (DigiKey)
- black 10 AWG, heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** crimper, yellow nest; stripper; rule; heat gun; 2 L bottle; meter

1. Cut 290 mm. Strip one end to **12 to 13 mm**. No solder, no ferrule. This end goes into the charger's V- clamp. <!-- src: sheet C12 -->
2. Lay the bare tip on zero and trim for **280 mm** (+10/-0) to the hole centre. <!-- src: sheet C12 -->
3. Slide on 20 mm of heat-shrink, strip 7.1 mm, crimp the ring in the yellow nest.
4. Hang 2.1 kg on the ring for 10 s, then shrink the sleeve over the barrel.
5. Label both ends **P2 CHG-**. Put Kapton over the bare tip.

**Check:** 280 to 290 mm. Tip to ring 0.1 Ω or less.
**If it's wrong:** cut a new 290 mm. One spare ring is left after the trials, shared by C11 to C14. Once it is used, a second mistake waits for a new order.

### 6.14 C11: relay to the charger fuse
*README 9a and 12a · 20 min · live: nothing*

**Why:** this wire carries the charger's current from the relay to its fuse.

**Have ready**
- [W6] ×1 push-on, yellow, DNF10-250FIB-D (DigiKey)
- [W4] ×1 ring M8, yellow, PN10-56R-D (DigiKey)
- red 10 AWG, heat-shrink Q5-3X-3/8 (from 6.1)

**Tools:** crimper, yellow nest; stripper; rule; heat gun; 2 L bottle; meter

1. Cut 400 mm. Strip one end to **9.5 mm** and crimp the push-on. <!-- src: sheet C11 -->
2. Lay the push-on's front tip on zero and trim for **390 mm** (+10/-0) to the hole centre. <!-- src: sheet C11 -->
3. Slide on 20 mm of heat-shrink, strip 7.1 mm, crimp the ring.
4. Hang 2.1 kg on each end for 10 s, then shrink the sleeve over the ring's barrel.
5. Label both ends **P1b RELAY 87**.

**Right way round:** push-on to relay tab 87, ring to the outer stud of the double fuse block 2151. **Never on the main fuse block 5191:** there the board can't switch the charger wire off, and only 250 A protects a 10 AWG wire. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 4 -->

**Check:** 390 to 400 mm. Tip to ring 0.1 Ω or less. The push-on grips a relay tab and comes off by hand with a firm pull. <!-- src: README step 9a -->
**If it's wrong:** loose on the tab: compare with your readings in 6.1a. Three spare push-ons are left after the trials, one spare ring.

## Vendor cables: how to check them

The vendor builds to drawings, so check each cable when it arrives, before any of them goes near the pack. Measure to the drawing's datum: the housing's front face, a ring's hole centre or a stripped tip. **A wire on the wrong pin can put pack voltage on a signal pin and kill the board.**

**Which pin is which.** Hold the white plug with the **wires toward you and the latch on top**. <!-- src: BMS board pad positions (bms.kicad_pcb J202 to J208) and Molex SD-5557-003 numbering via docs/tesla-shunt.md; the two agree -->

| Plug | Top row, left to right | Bottom row, left to right |
|---|---|---|
| 8-way (J2) | 8, 7, 6, 5 | 4, 3, 2, 1 |
| 6-way (J3, J6) | 6, 5, 4 | 3, 2, 1 |
| 4-way (J5 and LED J1) | 4, 3 | 2, 1 |
| 2-way (J4, J7, J8) | 2 | 1 |

![Pin numbers of the four plugs, seen from the wire side, latch on top](fig/06_minifit_pins.png)

Pin 1 is **bottom right**. The numbers run right to left, bottom row first. Go by position and colour, not by numbers moulded on the plug: Molex says those can vary. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 2 -->

| Cable, plug | Top row, left to right | Bottom row, left to right |
|---|---|---|
| C02, J3 | black, empty, orange | empty, red, empty |
| C04, J4 | black | red |
| C05, J6 | empty, white, empty | blue, empty, red |
| C06, J7 | brown | white |
| C07, J8 | black | blue |
| C08, J5 and LED board | black, black | orange, red |

<!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 2 pin table, placed with the pin positions above. C09 and C16 have JST plugs: see 6.21 and 6.22 -->

**On every cable:**
- Compare the colours by position with the table above, then measure each wire end to end: under 1 Ω to its own pin, open to all others. Touch the pin at the front of the plug, don't push the probe in.
- From the front, all metal pins sit at the same depth. Tug each wire by hand: it must not move back.
- At the crimp no strand sticks out and the insulation is gripped.
- J3 and J6 are both 6-way. J4, J7 and J8 are all 2-way. **Only the label tells them apart**, so a cable without its label gets one now. The list of what goes wrong is in 6.23b.

### 6.15 C02: board supply and pack taps
*README 7 · 10 min · live: nothing*

**Why:** a ring on the wrong stud can start a fire, so each ring gets its stud's name here. Red and orange also have no fuse small enough for their wire until the board, only the 250 A and the 50 A. That is why their length has an upper limit. <!-- src: sheet C02 -->

**Have ready**
- cable C02 (cable vendor)

**Tools:** meter, rule, paper labels, tape, pen

| Pin | Seen from the wires | Colour | Length, mm | Ring goes to |
|---|---|---|---|---|
| 2, B+ | bottom middle | red | 162 to 167 | 5191 top stud |
| 4, LOAD+ | top right | orange | 150 to 155 | 2151 inverter stud |
| 6, GND | top left | black | 380 to 390 | shunt node A |
| 1, 3, 5 | the other three | empty | | |

<!-- src: sheet C02 rev AH: 162 -0/+5, 150 -0/+5, 380 +10/-0 -->

1. Check colours, pins and lengths against the table.
2. The plug says POWER J3. The three tails say B+, LOAD+ and GND. Add a label with the stud's name 30 mm behind each ring:
   - red: **B+: MAIN FUSE BLOCK 5191, TOP STUD. LAST**
   - orange: **LOAD+: DOUBLE FUSE BLOCK 2151, INNER STUD**
   - black: **GND: SHUNT NODE A. NEVER ON A FUSE BLOCK: FIRE**
3. Put an M8 bolt through each ring.
4. Count the ties: one, within 25 mm of the plug, and no other. <!-- src: sheet C02 -->
5. Wrap the B+ ring in Kapton.

**The mistake that burns:** the black ring on the 5191 stud. It fits and it reaches. Pack + then runs through C02's black wire, the board and C01's thin black wire to pack -, about 200 to 300 A ⚠️ (an estimate). The wires burn before the 250 A fuse is sure to open. Red and orange swapped is the next worst: the board can overheat. The measurement of this plug in section 11 catches both. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 4 -->

**Check:** black is top left, orange top right, red bottom middle. Each label names the stud in the table. Each ring reads under 1 Ω to its pin and open to the others.
**If it's wrong:** don't move pins yourself, send it back. Black and red swapped puts the pack on the board backwards.
**Stop if:** red is longer than 167 mm or orange longer than 155 mm. Up to the board, only the 250 A and the 50 A fuse stand before them, far too big for this wire. Extra length is not allowed. <!-- src: sheet C02 note -->

### 6.16 C04: contactor coil
*README 0a · 5 min · live: nothing*

**Have ready**
- cable C04 (cable vendor)

**Tools:** meter, rule

| Pin | Seen from the wires | Colour | Length, mm | Goes to |
|---|---|---|---|---|
| 1, X1 + | bottom | red | 130 to 140 | contactor's red lead |
| 2, X2 - | top | black | 130 to 140 | contactor's black lead |

<!-- src: sheet C04 rev AH -->

1. Check colours, pins and lengths.
2. Look at the free ends: 9 to 10 mm bare, twisted and tinned. <!-- src: sheet C04, 9.5 ±0.5 -->
3. Check the label: GV14 COIL J4.

**Check:** red bottom, black top, no contact between them.
**If it's wrong:** colours swapped: send it back. Bare ends too short: strip them to 9.5 mm. There is 10 mm to spare only if the wire is at its longest.

### 6.17 C05: charger relay and mains sense
*README 0a · 10 min · live: nothing*

**Why:** white has no small fuse of its own: with the relay closed, only the 30 A charger fuse stands between it and the pack. That is why its length is limited. It also has to arrive bare and untinned, because solder in a crimp loosens. <!-- src: sheet C05 -->

**Have ready**
- cable C05 (cable vendor)

**Tools:** meter, rule, the relay

| Pin | Seen from the wires | Colour | Length, mm | Goes to |
|---|---|---|---|---|
| 1, coil + | bottom right | red | 140 to 150 | relay 86, push-on |
| 3, coil - | bottom left | blue | 170 to 180 | relay 85, push-on |
| 5, sense | top middle | white | 160 to 165 | bare end, into C10's push-on |
| 2, 4, 6 | the other three | empty | | |

<!-- src: sheet C05 rev AH: 140 +10/-0, 170 +10/-0, 160 -0/+5 -->

1. Check colours, pins, lengths and the yellow label RELAY J6, with tails marked 86, 85 and 30.
2. Look at the white wire: 19 to 20 mm bare, **not** tinned, not folded, with a slug of insulation left on the tip. Leave the slug on until 6.24. <!-- src: sheet C05 -->
3. Push red on relay tab 86 and blue on tab 85. Take the reading under Check, then pull them off by hand.
4. Count the ties: one, within 25 mm of the plug.

**Check:** the three wires on pins 1, 3 and 5 in the colours above. Both push-ons grip. With both on the relay: pin 1 to pin 3 about 90 Ω, and white open to both. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 1, reading 2 -->
**If it's wrong:** the white end is tinned: don't crimp it. Cutting it back makes the wire too short, so ask the vendor for a new cable.
**Stop if:** white is longer than 165 mm. <!-- src: sheet C05 -->

### 6.18 C06: inverter on and off
*README 14 · 5 min · live: nothing*

**Why:** the board stops the inverter by closing this contact. An open cable means the inverter runs whenever it has power. <!-- src: connector-pinout-check.md section 3 -->

**Have ready**
- cable C06 (cable vendor)

**Tools:** meter, rule

| Pin at J7 | Seen from the wires | Colour | Length, mm | Pin at the inverter plug |
|---|---|---|---|---|
| 1 | bottom | white | 170 to 180 | 1 |
| 2 | top | brown | 170 to 180 | 2 |

<!-- src: sheet C06 rev AH -->

1. Check length, continuity and the label INV REMOTE J7.
2. Try the small plug (JST XHP-2) in the inverter's CN301, unpowered, then take it out.

**Check:** two separate wires, both under 1 Ω.
**If it's wrong:** swapped wires do no harm here, because it is only a contact that closes. Wires touching each other hold the inverter off. An open wire means the board can't hold it off.

### 6.19 C07: wake button
*README 0a and 17 · 5 min · live: nothing*

**Have ready**
- cable C07 with its button (cable vendor)

**Tools:** meter, rule

| Pin | Seen from the wires | Colour | Length, mm | Goes to |
|---|---|---|---|---|
| 1 | bottom | blue | 300 to 310 | button lug 1 |
| 2 | top | black | 300 to 310 | button lug 2 |

<!-- src: sheet C07 rev AH -->

1. Check length and the label BUTTON J8. The button's nut must be in the bag, loose.
2. Put the meter on the two pins of the plug and press the button ten times.
3. Pass the plug through the button's nut and through the lid hole. Both have to let it through. <!-- src: README step 17 (e) -->

**Check:** open at rest, under 1 Ω pressed, every time. <!-- src: sheet C07 -->
**If it's wrong:** closed at rest: wrong button or a short. This is the only thing that wakes the board, so don't start the board tests without a good one.

### 6.20 C08: LED board
*README 14 · 5 min · live: nothing*

**Have ready**
- cable C08 (cable vendor)

**Tools:** meter, rule

| Pin, same at both ends | Seen from the wires | Colour | Length, mm |
|---|---|---|---|
| 1, +5 V | bottom right | red | 160 to 170 |
| 2, data | bottom left | orange | 160 to 170 |
| 3, GND | top right | black | 160 to 170 |
| 4, GND | top left | black | 160 to 170 |

<!-- src: sheet C08 rev AH -->

1. Check both plugs against the table. Pin 1 goes to pin 1, 2 to 2, and so on.
2. Check for the orange label at both ends: LED ONLY, 2 x 2, J5.

**Check:** red reads open to both blacks and to orange. Pins 3 and 4 are separate wires that meet on the boards.
**If it's wrong:** red and black swapped puts 5 V backwards on the LED board. Send it back.

### 6.21 C09: the fan and its plug
*README 10 · 10 min · live: 12 V from the bench supply on the fan's plug*

**Why:** the fan cools the inverter and charger only if it blows into the box. <!-- src: README step 10 -->

**Have ready**
- cable C09 with the fan CFM-8015CF-130-301 (cable vendor)

**Tools:** 12 V bench supply with adjustable current limit (not ordered yet), meter, rule

| Pin | Colour | Length, mm |
|---|---|---|
| 1, +12 V | red, in an end position | 110 to 120, from the fan frame |
| 2, minus | black, in the middle | 110 to 120, from the fan frame |
| 3 | empty | |

<!-- src: sheet C09 rev AH -->

1. Check the colours and the label FAN CN100.
2. Hold the plug against the inverter's CN100, unpowered. Red must meet pin 1. ⚠️ Which end of the plug is pin 1 was not read from JST's drawing: look for the 1 beside CN100 on the inverter.
3. Set the bench supply to 12 V with a 0.4 A limit. Touch + to red and - to black at the plug. <!-- src: sheet C09, CN100 gives 12 V, 0.4 A at most -->
4. Feel which side blows. Mark that side "INTO THE BOX". <!-- src: README step 10 -->

**Right way round:** the side that blows faces the pack.

**Check:** the fan turns and draws about 0.26 A. <!-- src: docs/harness-pinouts/harness-pinouts.md C09 -->
**If it's wrong:** doesn't turn: check that red is +, then look at the crimps. Pull the thin 26 AWG leads by hand only, never with a weight: 10 N is their limit. <!-- src: sheet C09 -->

### 6.22 C16: inverter mains output
*README 17 · 10 min · live: nothing, the inverter is off*

**Have ready**
- cable C16 (cable vendor)

**Tools:** meter, rule

| Pin | Position | Colour | Length, mm | Goes to |
|---|---|---|---|---|
| 1, earth | first end | green/yellow | 300 to 310 | outlet G lug |
| 2, 3 | | empty | | |
| 4, N | fourth from the earth end | white | 280 to 290 | outlet N lug |
| 5 | | empty | | |
| 6, L | the other end | black | 280 to 290 | outlet L lug |

<!-- src: sheet C16 rev AH -->

1. Check colours, positions and lengths, and the label A2 AC OUT 120V.
2. Look at the free ends: 5.5 to 6.5 mm bare and tinned, no terminals.
3. With the inverter unpowered, try the plug in CN500, then **take it out again**. The green/yellow end sits nearest the inverter's big corner hole (M5). <!-- src: lanes/harness/fig/cn500_pin1_test.png, MEAN WELL drawing -->
4. Coil it loosely and put Kapton over each free end. The converter test in section 8 uses these bare ends (8.3). After that, 6.27 solders the outlet on.

**Check:** earth reads open to L and N, and L open to N.
**If it's wrong:** L or N on pin 1 puts 120 V on the lid and the case. Send it back, don't move the pins.
**Right way round:** ribs and a lock let the plug in only one way. Never force it: backwards, it puts 120 V on the inverter's case and the pack. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 4 -->
**Stop if:** any wire is in position 2, 3 or 5, or the plug needs force.

The plug stays off the inverter until the last mains test at the lid is done. The inverter's surge parts would conduct at 500 V. <!-- src: sheets C15, C17 -->

### 6.23 C01: the shunt cable you already have
*README 14 · 15 min · live: nothing*

**Why:** our notes disagree about its plug. Look at it now, because the second case needs parts that are not ordered. The car's plug also numbers its last four pins differently from ours, so number to number is wrong.

**Have ready**
- your shunt harness, on the shunt

**Tools:** meter, rule

1. Count the positions in the plug. **2 × 4** means 8 positions. **2 × 5** means 10 positions, 8 with metal in them.
2. Measure from the plug's front face to where the wires leave the shunt board: ____ mm.
3. Write your wire colours in the table. They may differ from the drawing.

**The map goes by signal.** Both plugs are seen with the **wires toward you and the latch on top**.

| Signal | Our plug, 2 × 4, J2 | Colour on the drawing | The car's plug, 2 × 5 | Your colour | Beeps |
|---|---|---|---|---|---|
| +5 V | 1, bottom right | red | 1, bottom right | ____ | ☐ |
| PIN8, not used | 2, bottom, second from right | violet | 2, bottom, second from right | ____ | ☐ |
| MISO | 3, bottom, third from right | blue | 3, bottom, third from right | ____ | ☐ |
| SCK | 4, bottom left | yellow | 4, bottom, fourth from right | ____ | ☐ |
| **GND** | **5**, top right | black | **6**, top right | ____ | ☐ |
| **NSS** | **6**, top, second from right | white | **7**, top, second from right | ____ | ☐ |
| **MOSI** | **7**, top, third from right | green | **8**, top, third from right | ____ | ☐ |
| **Overcurrent, PIN7** | **8**, top left | grey | **5**, bottom left | ____ | ☐ |

Positions 9 and 10 of the car's plug are empty. On its front, a moulded bridge joins the GND and NSS positions. ⚠️ It is not a catalog plug, so the meter decides, not the number. Joined number to number, the shunt gives no data. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 2; docs/tesla-shunt.md section 3a pin map (Chris's own probing), checked row by row; wire view mirrored from its front view; sheet C01 rev AH; docs/owner-requirements.md J2 pinout -->

4. **Continuity, all eight.** One probe in the plug, the other on the same signal at the far end of the lead. Tick a row only if it beeps there and at none of the other seven.
   - Lead with the car's plug at one end: use the positions in the table.
   - Wires soldered to the shunt board: GND beeps to the shunt's copper bar. ⚠️ Our notes don't record which of the other seven solder points is which signal. If you didn't note it when you made the lead, stop and ask before it goes on the board.

**If it ends in a 2 × 4:** it should fit J2. All eight rows must agree with the "Our plug" column.

**If it ends in a 2 × 5:** that is the car's own plug. It doesn't fit J2, and no catalog part is known to mate with it. Don't cut anything yet. Do 6.23a. <!-- src: docs/tesla-shunt.md section 3a -->

**Check:** 2 × 4: eight ticks, pin 1 is open to pin 5, and the length is about 170 to 180 mm ⚠️ (provisional on the drawing). Label it **SHUNT J2**. <!-- src: sheet C01, 170 +10/-0 PROV -->
**If it's wrong:** a wire on the wrong pin has to be moved in the plug, with a Mini-Fit extraction tool (not ordered yet). A cable that is longer is fine if the extra can be tied down.
**Stop if:** pin 1 and pin 5 are swapped or shorted. That is the supply of the shunt's chip.

### 6.23a Only for a 2 × 5 plug: a new plug on the shunt cable
*README 14 · 60 min, not in the totals · live: nothing*

**Why:** the board's header J2 takes a 2 × 4 plug. The old plug has to go, and that can't be undone.

**Have ready**
- [C01H] ×1 Housing, 8-way, Molex 39-01-2080 (DigiKey)
- [C01T] ×8 Crimp contact, Molex 39-00-0039 (DigiKey). Two spares <!-- the loose version of 39-00-0038, same contact -->
- your shunt harness (from 6.23)

**Tools:** crimper for Mini-Fit Jr contacts (not ordered yet); stripper for 22 to 24 AWG; calipers; side cutters; meter; 2 L bottle

1. With the old plug still on, look into its **front face, latch on top**. Write down each wire's colour and measure it to its signal at the shunt:

| Row | Left to right in the old plug | Left to right in the new plug, same view |
|---|---|---|
| Top | GND, NSS, MOSI, empty, empty | GND, NSS, MOSI, overcurrent (PIN7) |
| Bottom | +5 V, PIN8, MISO, SCK, overcurrent (PIN7) | +5 V, PIN8, MISO, SCK |

<!-- src: docs/tesla-shunt.md section 3a pin map (cavity labels from Chris's probing; Molex circuit numbers ⚠️); new plug: docs/owner-requirements.md J2 pinout, sheet C01 -->

   In this view only the overcurrent wire changes place: from bottom right to top right.
2. Tag every wire with its **new** pin number, by signal and never by the old number: +5 V 1, PIN8 2, MISO 3, SCK 4, GND 5, NSS 6, MOSI 7, overcurrent 8.
3. Lay the cable along its way to J2. Mark the cut for about 170 mm from the shunt board to the front of the new plug. ⚠️ Longer is safe, shorter is not.
4. Cut one wire at a time, close to the old plug, so that each keeps its tag. Keep the old plug.
5. Measure one wire: insulation 1.30 to 3.10 mm, size 24 to 18 AWG. ⚠️ The size of the shunt's own wires isn't known. <!-- src: make_sheets.py MFJ limits; docs/harnesses.md box-air NTC row -->
6. Strip 3.0 to 3.3 mm and crimp a contact. Crimp height over the strands: 0.80 to 0.90 mm on 22 AWG, 0.78 to 0.88 mm on 24 AWG. <!-- src: sheet C04, Molex ATS 638190901 rev A -->
7. Hang 2.1 kg on the first crimp for 10 s. Then make the other seven.
8. Push each contact into its position until it clicks. Tug it. Label the plug **SHUNT J2**.

**Right way round:** wires toward you, latch on top, +5 V is bottom right and GND is top right.

**Check:** before cutting, all eight wires are measured and tagged. Afterwards, all eight tags sit in the "Our plug" positions of 6.23, and each pin beeps to its own wire and no other. Pin 1 is open to pin 5.
**If it's wrong:** a bad crimp: cut it off and use a spare contact. Each try costs about 5 mm of wire.
**Stop if:** the wire is thinner than 24 AWG or its insulation is under 1.30 mm. The contact won't hold it.

### 6.23b Mark every plug, and know which ones fit the wrong place
*README 0a, before any board power · 20 min · live: nothing*

**Why:** several plugs fit each other's headers, and on the board only the mark tells them apart. Some wrong pairs destroy the board or the inverter.

**Have ready**
- cables C01, C02, C04 to C08 (from 6.15 to 6.23)

**Tools:** paper labels and tape, pen

1. Write the header number big on both faces of each plug: **J2** on C01, **J3** on C02, **J4** on C04, **J5** on C08, **J6** on C05, **J7** on C06, **J8** on C07. <!-- src: bringup.md step 00 -->
2. Colour the edge of each plug and its header with the same pen.
   The board and section 7 print these as J202 to J208: J2 is J202, and so on.
3. Plug in this order in the pack, so that a wrong header is already full: **J7** (on the bench, inverter end first), **J2**, **J3**, **J5** (LED board end first), **J6**, **J4**. **J8** goes last, with the lid. In the board tests, J4 also goes in before J8 comes near the board. Read plug and header aloud each time. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 1 -->
   Then read every label again. Counting full headers isn't enough: J4 and J7 swapped also fill both. Red and black belong to J4, white and brown to J7.
   In section 11 you measure the J3 and J6 plugs before they go in. A third reading there, inverter + to inverter -, catches swapped Powerpoles.
   Never plug with the pack connected, except J8 with the contactor open. <!-- src: connector-pinout-check.md section 4; bringup.md -->
4. A plug that goes in but doesn't click is in the wrong header. Take it out.

In the pack, some of these can't happen because the cable is too short: J3 in J2 or J6, J6 in J3, and J5 in J2 or J6 once its LED end is plugged. On the bench, with loose cables, all of them can. <!-- src: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 3, reach -->

A smaller Mini-Fit plug can also enter a bigger header at the pin 1 end, without locking. That is read from Molex's drawings and tried with the real parts, without power, in section 7. ⚠️

| Plug | Fits by mistake | What happens | How bad |
|---|---|---|---|
| J8 button | J4 | with the coil driver on, pressing the button shorts pack + through the 5 A board fuse and the coil drivers | **board damage** |
| J7 inverter remote | J4 | up to 14.6 V on the inverter's remote pins, no limit known ⚠️ | **possible inverter damage** |
| J7 | J6, pin 1 end | pack + on one remote pin ⚠️ | **possible inverter damage** |
| J7 | J8, or pin 1 end of J5 or J2 | up to 5 V on the remote pins ⚠️. With J7 and J8 swapped, the button no longer does its own job. White and brown is J7, blue and black is J8 | not known |
| J6 relay and sense | J2, pin 1 end | the charger's 14.2 V reaches the shunt interface chip | **board damage** |
| J3 board supply | J2, pin 1 end | pack - and LOAD+ land on the shunt pins. Harmless while the load side is dead, not when it is live | **board damage** |
| J5 LED board | J6, pin 1 end | pack + on the LED board's 5 V. Little current while the LED board has no other path to pack - ⚠️ | **avoid**, LEDs at risk |
| J4 contactor coil | J5 or J2, pin 1 end | 5 V on the coil. The contactor closing without the board is unlikely, not excluded ⚠️ | **check** |
| J4 | J8 | the board sees the button held, the contactor can't close | low |
| J4 | J7 | coil dead, the contactor can't close | none |
| J8 | J7 | button dead | none |
| J8 | J5 or J2, pin 1 end | pressing it shorts 5 V, the board may reset | low |
| J5 | J2, pin 1 end | LEDs on the 5 V rail without their current limit, no shunt reading | low |
| J3 | J6 | every wire on an unused pin, the board stays off | none |
| J6 | J3 | every wire on an unused pin, the relay can't close | none |
| J5 | J3, pin 1 end | nothing, that header has no supply without its own plug | none |
| J4, J7 or J8 | J3, pin 1 end | nothing | none |
| J4 or J8 | J6, pin 1 end | no circuit | none |
| J4, J7 or J8 | J2, far end | shunt signals wrong, J7 not known ⚠️ | low |
| C08, either end | J5 or the LED board | wired pin for pin, so both ways round work | none |

<!-- src: lanes/pcb/bms/design/connector-pinout-check.md section 4 (24 Dec, from Molex drawings and the ordered board files) -->

**Away from the board:**

| Part | Fits by mistake | What happens | How bad |
|---|---|---|---|
| Both red Powerpoles (C13) with both black (C14) | each other's inverter contacts | the inverter is reversed: its internal fuses open, and its manual says reverse polarity damages it | **inverter damage** |
| **One** red Powerpole with **one** black, or a C13 ring on node B | each other's place | a dead short through the inverter's joined contacts. The 50 A fuse or the inverter's fuses open. A steady 0 Ω from inverter + to inverter - shows it | **inverter damage** |
| LOWER and UPPER of the same colour | each other's contact | same circuit, but the wire lengths no longer suit | low |
| C10's yellow push-on | relay 87, and C11's on 30 | nothing: it is the same contact the other way round, and the sense wire moves with C10 | none |
| C05 red push-on | relay 85, and blue on 86 | nothing: this relay has no diode in the coil | none |
| C05 blue push-on | relay 30 or 87 | charger or pack + lands on the relay driver, which dies when the relay is switched on. The 90 Ω reading in 6.17 and section 11 catches it | **board damage** |
| C06 at the inverter, 2-way | fan header CN100, 3-way | should not fit. If it did, the board's contact would short the inverter's 12 V fan supply ⚠️ not tried | low |
| Fan plug C09, 3-way | remote header CN301, 2-way | should not fit ⚠️ not tried | low |
| C02's red and orange rings | each other's stud. **Both reach** | with the contactor open, pack + flows through the board to the inverter side: up to 1.3 A, 16 W in a 5 W resistor. No fuse opens and the board can overheat. The inverter side is live though the pack looks off. The J3 plug reading in section 11 catches it | **fire risk** |
| **C02's black ring** | **the 5191 stud. It reaches** | pack + to pack - through C02's black wire, the board and C01's thin black wire, behind only the 250 A fuse. The J3 plug reading catches it | **FIRE** |
| C02's black ring | the 2151 inverter stud | the board's ground sits on the load side's +. If the contactor closes, a thin wire may burn before the 50 A fuse opens ⚠️ | **fire risk** |
| C11's or C13's M8 ring | the 5191 stud | goes round the contactor and the small fuse: the board can't switch it off, and only 250 A protects a 10 AWG wire. On the 5191 go only the main fuse, the strap and C02's red ring | **fire risk** |
| C12's or C14's ring | shunt node A | that current isn't measured, so the board has no overcurrent trip for it. Of the cables, only C02's black ring goes on node A | **no trip** |
| C10 and C12 at the charger | each other's screw | the charger sits backwards on the pack through the relay. If the relay closes, fuses open and the charger is dead. Red goes in V+, black in V- | **charger damage** |
| C15 or C16, live and earth | each other's screw, lug or pin | 120 V on the pack's metal case. The meter tests in section 12 come before the wall cord | **electric shock** |
| C15 or C16, live and neutral | each other's place | it works, but the live side is on the wrong blade | wrong, fix it |
| C16's plug | CN500 backwards, by force | 120 V on the inverter's case and the pack. Ribs and a lock block it | **electric shock** |
| C11's and C13's M8 rings | each other's stud on the double fuse block | the inverter hangs on the 30 A fuse, which opens under load. The charger wire sits behind 50 A | wrong protection |
| Battery socket SB175 | any other grey SB175 | another battery or charger connects straight to the pack | **never** |

<!-- src: MEAN WELL NTS-400P-SPEC 2026-03-26 (battery polarity: internal fuse open; CN301 S2B-XH-A, CN100 B3B-XH-A) and NTS/NTU manual ver 12; TE F4 Rev 0217 p. 3 (NO version, coil without diode) and p. 4 (B1052-C642 = NO); C02, C05, C10 to C16 rows: lanes/pcb/cables/pin-check-AH.md (58e7699e) section 4; fuses README step 6; SB175 README step 15-P -->

**Check:** every plug has its number on both faces, and each number matches the cable's label.
**If it's wrong:** a label that doesn't match: go back to the cable's own step and identify it by colours and pins.
**Stop if:** power was on with a plug in the wrong header. Switch off, don't "try again", and repeat the board checks of section 7 before you go on.

![The board's plugs in their headers, with the pairs that fit each other in the same colour](fig/06_misplug_board.png)

### 6.24 C10: charger plus, with C05's sense wire in the same push-on
*README 0a, before the charger goes in at 2 · 30 min · live: nothing*

**Why:** the board sees through the thin wire whether the charger has mains, so the wire has to sit on the charger's side of the relay. The push-on is the only place where it fits. <!-- src: docs/harness-pinouts/harness-pinouts.md C05; home-build-buy-list.md -->

**Have ready**
- [W6] ×1 push-on, yellow, DNF10-250FIB-D (DigiKey)
- red 10 AWG, heat-shrink Q5-3X-3/8 (from 6.1)
- [V05] ×1 cable C05 (from 6.17)
- the two samples that held (from 6.4)

**Tools:** the **same** crimper and nest as 6.4; stripper; rule; heat gun; 4 L jug; meter

Do this only when both samples of 6.4 held, and C05 has passed 6.17. Do it before C10 goes into the charger: afterwards the crimper has no room.

1. Cut 140 mm. Strip one end to **12 to 13 mm**: no solder, no ferrule. This end goes into the charger's V+ clamp. <!-- src: sheet C10 -->
2. Lay the bare tip on zero. Trim the other end so the push-on's front tip will land at **130 mm** (+10/-0). Strip it to **9.5 mm**. <!-- src: sheet C10 -->
3. Label the charger end **P1a CHG+** and the other end **RELAY 30**.
4. Pull the insulation slug off C05's white wire. Fold its bare 19 to 20 mm back on itself to 9.5 mm.
5. **Slide 20 mm of heat-shrink over both wires now.** C05's plug blocks it afterwards. <!-- src: sheet C10 -->
6. Lay the fold along the red strands, twist lightly, push all strands into the push-on and crimp in the yellow nest.
7. Tug the white wire firmly by hand and hang 2.1 kg on the red wire for 10 s. Don't hang the jug on the white wire: the samples have proven that crimp.
8. Slide the heat-shrink up against the push-on's sleeve and shrink it over both wires.
9. Put Kapton over the bare tip. C05 now hangs on C10, so keep them together in one bag.

**Right way round:** the bare tip goes to the charger, the push-on to relay tab 30.

**Check:** 130 to 140 mm. Bare tip to push-on 0.1 Ω or less. Push-on to pin 5 of C05's plug (top middle) under 1 Ω, open to pins 1 and 3.
**If it's wrong:** cut the push-on off just behind the barrel and the white wire is about 10 mm too short, so C05 is lost with it. Look twice before you squeeze.
**Stop if:** a strand is left outside. It could touch the tab next to it.

At the first charge this push-on is checked for heat, because Panduit gives no current rating for it (section 13). <!-- src: sheet C10; README step 19 -->

![C10's push-on: folded thin wire beside the thick one, sleeve waiting behind](fig/06_c10_fold.png)

### 6.25 C04: splice onto the contactor's own leads
*README 5, but after the board tests and just before the power bay goes into the pack · 35 min · live: nothing*

**Why:** the contactor comes with bare leads and no plug. The splice waits until the board has driven the real coil, because until then C04 is used loose in the board tests, with a 12 Ω load and then with test clips on the coil. <!-- src: team lead 24 Dec; bringup.md steps 13 to 15 -->

**When, in order**
- Section 9: the power bay is built, shaken and left for its 24 h **without** this splice. The contactor's leads stay **uncut**, coiled and taped to the contactor.
- Section 7: the board tests, with C04 loose.
- **Now:** this step, on the bench. Next the bay goes into the pack.

**Have ready**
- [C1] ×2 solder sleeve CWT-9002 (DigiKey)
- one more sleeve from the spares, for the trial
- [V04] ×1 cable C04 (from 6.16, back from the board tests, unplugged)
- the finished power bay with the contactor (from section 9)

**Tools:** hot air gun that reaches about 343 °C (not ordered yet), stripper, side cutters, rule, calipers, meter, full 2 L bottle, tape

1. Take the test clips off. Uncoil the contactor's two thin leads: **red is X1 +, black is X2 -**. <!-- src: docs/maker-rules.md GV14 row, Sensata datasheet p. 3 -->
2. Cut each to **175 mm**, from where it leaves the contactor's cap to the tip. Cut long rather than short. Keep both cut-off pieces, about 200 mm each. <!-- src: lanes/pcb/cables/README.md rev M; leads 38 cm: Sensata p. 3, 380 - 175 = 205 -->
3. Compare the bare strands of a cut-off piece with C04's. ⚠️ Sensata doesn't give the size of these leads. The sleeve needs them to be 22 AWG or thicker. <!-- src: lanes/pcb/cables/README.md rev M: 1250 to 3500 CMA -->
4. **Trial:** join the two cut-off pieces to each other with the spare sleeve, the way steps 5 to 9 describe. When it is cold, hang 2.1 kg on it for 10 s.
5. Strip **9.5 mm** of the contactor's red lead and twist it. C04's end is already bare and tinned. Slide a sleeve over the red lead, well back.
6. Lay red on red, bare ends overlapping by at least **6 mm**. <!-- src: TE RPIP-824-00 rev G via lanes/pcb/cables/README.md -->
7. Centre the sleeve's solder ring over the overlap.
8. Hot air at about **343 °C**: warm the middle until the solder ring has melted and flowed, then the two coloured end rings. Point the air away from the contactor and the bay, with a piece of cardboard behind the joint. <!-- src: TE RPIP-824-00 rev G -->
9. Hold still until it is cold. Do black on black the same way.
10. **Pull test:** hold the contactor's lead between two fingers next to the sleeve, so that its cap takes no load. Pull C04's wire firmly by hand for 10 s. Do both wires.
11. **Shake:** hold the lead 50 mm from the splices and shake it gently for 10 s. Don't shake the bay again.
12. Tape the lead and its plug on top of the contactor.

**Right way round:** red to red, black to black.

**Check:** the trial holds 2.1 kg (20 N, our figure for thin crimps, borrowed ⚠️). Through the clear sleeve the solder ring is gone, with a fillet of at least 4.5 mm along the wires, and both end rings have sealed. After pull and shake nothing has moved. At the plug, pin 1 (red) to pin 2 (black) reads the same as before the shake, neither a short nor open. <!-- src: TE RPIP-824-00 rev G; 20 N: sheet pull tests; ⚠️ coil resistance not sourced -->
**If it's wrong:** solder ring still visible: heat again. A joint moves, or red is on black: cut it out and redo it. Seven sleeves are left after the trial, but each redo shortens the leads by about 20 mm, and only about 50 mm is spare. <!-- src: lanes/pcb/cables/README.md rev M, total slack about 50 -->
**Stop if:** the contactor's lead is clearly thinner than C04's. It then needs the smaller sleeve CWT-9001, which is in no order.

# The lid's mains cables, finished at the bench

These three steps used to be done over the open pack. Now every joint of the lid is made here, on a clear bench with no cell near it, and the lid only gets finished cables. <!-- src: README steps 0a and 17: "nothing is soldered or crimped at the pack" -->

**When, in order**
- After 8.12, which tries the bare inlet and outlet in the lid. If the lid isn't here yet, 6.26 and 6.28 can go first: the inlet goes into the lid from inside, wires and all.
- **6.26 and 6.28 before 9.20.** There C15's plug goes into the charger for good, and from then on the inlet hangs on it.
- **6.27 after 8.3**, which needs C16's bare ends, and before 12.11. It doesn't hold up the pack: it can wait until C16 has come.

### 6.26 C15's black and white onto the inlet
*README 0a · 30 min · live: nothing*

**Why:** once C15 is in the charger and the charger in the pack, this end can only be reached beside live copper. <!-- src: README steps 0a and 2 -->

**Have ready**
- the inlet with its earth lead (from 6.10), tried in the lid (8.12)
- C15 with its three free ends (from 6.9), not yet in the charger
- heat-shrink Q5-3X-1/4 (from 6.1)

**Tools:** soldering iron and solder, stripper, rule, heat gun, meter, 2 L bottle, vice

1. Take the Kapton off the black and white ends.
2. Trim so the lug hole is **350 mm** (+10/-0) from the stripped tip in the plug. That is the pen mark from 6.9: the lug hole goes at the mark or up to 10 mm past it. <!-- src: sheet C15 -->
3. Strip **6 mm**. Slide a **12 mm** boot of Q5-3X-1/4 on each. <!-- src: sheet C15 -->
4. Read the letters at the inlet's lugs: black to **L**, white to **N**. Hook or wrap as in 6.10, and solder.
5. When cold, hold the inlet in the vice between wood and hang 2.1 kg on each wire for 10 s.
6. Shrink each boot over lug, joint and at least 5 mm of insulation.
7. Leave green/yellow free. It parts from the other two about 12 mm before the inlet and gets its own ring in 6.28. <!-- src: sheet C15 -->

**Right way round:** black on L, white on N.

**Check:** no bare metal on L or N. The insulation ends 2 mm or less from each joint. L, N and earth read open to each other at the lugs. Both joints hold 20 N.
**If it's wrong:** L and N swapped: cut the boots, unsolder and swap. Each wire can lose about 10 mm, not more. Shorter than that: cut new wires and make 6.9 again.

### 6.27 C16 and the outlet's earth lead onto the outlet
*README 0a · 40 min · live: nothing, the inverter is off and C16 is not plugged in*

**Why:** soldered here, the outlet goes into the lid as one finished piece. C16's plug and the earth ring fit through the lid's outlet opening. <!-- src: README step 17 (a): plug VHR-6N 23.7 × 10.5 mm, opening 24.8 mm square, at least 24.5 after the coat -->

**Have ready**
- [W2] ×1 ring M4, red, PN18-8R-C (DigiKey)
- [C5] ×1 cable tie 100 mm, PLT1M-C (DigiKey)
- the mains outlet (from section 4), tried in the lid (8.12)
- cable C16 (from 6.22), back from 8.3, its plug **not** on the inverter
- 18 AWG green/yellow (from 6.1)
- heat-shrink Q2-F3X-1/4 (from 6.1)

**Tools:** crimper, red nest; soldering iron and solder; stripper; rule; heat gun; side cutters; meter; 2 L bottle; 4 L jug

1. Cut 140 mm of green/yellow. Strip one end to 6 mm and crimp the PN18-8R-C, red nest. Hang 4.1 kg on it for 10 s. <!-- src: sheet C17, 40 N per lead at the lid stud -->
2. Lay the hole centre on zero, trim the other end for **130 mm** (+10/-0) and strip it to **6 mm**. Label it **PE OUTLET**. <!-- src: README step 17; docs/harnesses.md -->
3. Before any solder, try C16's green/yellow and this lead together in the outlet's G lug. ⚠️ The hole isn't dimensioned. <!-- src: README step 0a; sheet C17 -->
4. If the lid is here, hold C16's plug and the ring to its outlet opening: both must pass. The wires go on the outlet **outside** the lid, never through the opening first.
5. Slide **15 mm** of Q2-F3X-1/4 on C16's black and white. <!-- src: sheet C16; README step 0a -->
6. Solder black to **L**, white to **N**, and both green/yellow wires to **G**. No sleeve on G.
7. When cold, hang 2.1 kg on each wire for 10 s.
8. Shrink the two sleeves over the L and N lugs and joints.
9. Tie C16's three leads together about **20 mm** below the lugs. <!-- src: README steps 0a and 17 -->

**Check:** at C16's plug: position 6 to the L lug, 4 to the N lug, 1 to the G lug and to the ring, each 0.1 Ω or less and open to the other two. The outlet has shutters, so a probe in a slot reads open on a good one. Measure at the lugs. <!-- src: README step 17 (g) -->
**If it's wrong:** both earth wires don't fit in the G lug: wrap the second one round the outside of the lug, at least half a turn, and solder both. Then pull each on its own.
**Stop if:** L or N reads anything but open to G.

### 6.28 C15's earth ring, and the last test of the finished mains lead
*README 0a · 30 min · live: 500 V DC from the insulation tester between the tied L and N and the earth rings, during instruction 6 only*

**Why:** this ring is the charger's only earth. The test is the last one with both ends of the lead in your hands: after 9.20 its plug is inside the charger.

**Have ready**
- [W2] ×1 ring M4, red, PN18-8R-C (DigiKey)
- C15 with the inlet on it (from 6.26)

**Tools:** crimper, red nest; stripper; rule; 4 L jug; meter; 500 V DC insulation tester that reads at least 100 MΩ (not ordered yet)

1. Trim C15's green/yellow for **460 mm** (+10/-0) from the stripped tip in the plug to the ring's hole centre. The pen mark from 6.9 is at 460 mm. <!-- src: README step 17; sheet C15 -->
2. Strip 6 mm and crimp the PN18-8R-C, red nest. Label it **PE CHARGER**.
3. Hang 4.1 kg on it for 10 s. <!-- src: sheet C17, 40 N per lead at the lid stud -->
4. Meter from each slot of the C13 plug to the inlet: L slot to the L pin only, N slot to the N pin only.
5. C13 earth slot to the ring PE CHARGER. The inlet's earth pin to the ring PE INLET. The two rings don't meet yet, so earth slot to earth pin reads open.
6. Clip the two rings together and the tester's - lead on them. Join the inlet's L and N pins and clip the + lead there. Lay the cable on dry wood, hands off, and test at **500 V DC**. **Never test between L and N.** Let the tester discharge before you touch anything. Write it down: `reading ____` MΩ.
7. Take the clips off. Put Kapton round each ring and tape both flat to the inlet's body, so they can't swing.

**Check:** each slot 0.1 Ω or less to its own pin or ring and open to every other one. L and N together to earth: 100 MΩ or more. The ring holds 40 N. C15's earth is longer than its black and white, so it goes taut last. <!-- src: README step 0a; sheet C15 -->
**If it's wrong:** the ring slides: cut it off at the barrel and use the spare. The wire has 10 mm for that, not more. Under 100 MΩ: open the boots of 6.26, look for a stray strand or burnt insulation, dry it and test again.
**Stop if:** a slot goes to a wrong pin, any wire moves at 40 N, or the insulation stays under 100 MΩ. Don't put it in the charger.
