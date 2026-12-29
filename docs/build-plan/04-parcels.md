## 4. Opening the orders

At the end of this section every part is counted, measured where it matters, and lies in a labelled bag named after the section that uses it. Do one step per parcel, on the day it comes: a wrong part found now costs a week of waiting, found in section 11 it costs that week with the pack half built. All 16 steps together take about 9 h 40 min. You can stop after any step. Only the cells are live.

### 4.1 Bags, labels and how to count
*once, before the first parcel · 20 min · live: nothing*

**Why:** eight steel and nylon M3 screws look alike and do different jobs. An M3 × 6 where an M3 × 4 belongs pokes out inside the case.

1. Work over a tray. Open one parcel at a time and keep its packing slip.
2. Count against the slip first, then against the table here. "Buy" is what was ordered, "need" what the pack uses. The rest is spare.
3. Measure button head screws **under the head** to the tip. Pan heads the same way.
4. Write three things on each bag: code, size, section. Copy the bag names below.
5. Put the spares in the same bag, never in a common box.
6. A part that is wrong, bent or missing: photograph it with the slip beside it and write it on the record sheet. Look in "if wrong" before you open the next parcel.

**Bags to write now**

| Bag label | What goes in | Section |
|---|---|---|
| EARTH, WALLS AND REAR PLATE plus-y: M3 × 4 | [S14] ×4, [S15] ×4 | 9 |
| EARTH, REAR PLATE minus-y: M3 × 5 | [D10] ×1, [S15] ×1 | 9 |
| EARTH STUDS M4: **zinc steel** nut | [S2] ×2, [S19] ×2 | 9 (one set), 12 (one set) |
| FLEX: M3 × 5 | [D10] ×5 | 10 |
| CHARGER SIDES: M3 × 5 | [D10] ×2 | 11 |
| CHARGER FEET: M3 × 16 | [D11] ×2, [D12] ×2 | 11 |
| LED BOARD: M3 × 12 | [S6] ×4, [S7] ×4, [S8] ×4 | 10, 11 |
| INVERTER: M3 × 8 steel | [D9] ×4, [S5] ×2, [S8] ×4 | 11 |
| CONTROL BOARD: M3 × 8 | [D9] ×1 steel, [D7] ×7 nylon, [D6] ×4 | 11 |
| INLET: M3 × 10 | [S10] ×2, [S11] ×2, [S12] ×2 | 12 |
| LID: M3 × 6 | [S4] ×6, [S5] ×6 | 12 |
| PLATES: M4 × 6 | [S1] ×14, [D5] ×14 | 9, 11 |
| MINUS RAIL: M4 × 6 | [S1] ×1, [S19] ×1 | 11 |
| PARKING: M4 × 40 | [BS3] ×4, [BS2] ×4, [D5] ×4 | 9 |
| MODULE: cell nuts | [M1] ×16, [J11] ×16, the 16 nuts that came with the cells | 10 |
| MODULE: rods and end plates | [M2] ×8, [M4] ×8, [M3] ×4 | 10, 11 |
| DECK 1: standoffs | [M5] ×4, [M6] ×12, [M7] ×4 | 10, 11 |
| DECK 1: only if the bars sit low | [M5b] ×4, [M6b] | 10 |
| RELAY: M4 × 12 steel | [M7] ×1 | 11 |
| DECK 2 AND BAY: nylon | [D1] ×5, [D2] ×9, [D3] ×8, [D4] ×4, [D5] ×8 | 9, 11 |
| POWER BAY: bolts and nuts | [J1] ×1, [J2] ×1, [J3] ×1, [J4] ×1, [J5] ×1, [J6] ×2, [J7] ×1, [J8] ×1, [J9] ×1, [J10] ×2, [J13] ×3, [J14] ×2, [J15] ×2, [J16] ×2 | 9 to 12 |
| FAN: M5 × 10 | [S9] ×4 | 11 |

<!-- src: hardware-bom.md rows, counts equal parts.csv need; D5 = 14 plates + 8 deck-2 posts + 4 parking -->

**The look-alikes**

| Pair | How to tell them apart | What happens if swapped |
|---|---|---|
| M3 × 4 and M3 × 5 | calipers: 4.0 against 5.0 mm. Reject a × 4 longer than 4.24 <!-- src: maker-rules.md, M3 x 4 length limit 4 ±0.24 --> | too long: tip in the lid's way; too short: too little thread in the rear plate's two-ring joint |
| M3 × 8 steel and nylon | nylon is white or clear and light, cross recess; steel has a hex | steel in a nylon place bridges the control board's corner to deck screws |
| M4 × 10 and M4 × 12 nylon | calipers | × 12 on top of the bay can meet the lower screw inside the standoff |
| M4 × 12 nylon and steel | recess: cross against hex | nylon at the relay lets it move |
| M4 thin nut, zinc steel and stainless | a magnet jumps to the zinc steel one, hardly or not to stainless | a stainless nut can seize on the earth stud |
| M4 standoff 24 mm steel and 22 mm aluminium | magnet, and length | bars bend or hang free |
| Shims 0.5 and 0.2 mm | calipers on a stack of five: 2.5 against 1.0 mm | deck height wrong |
| M3, M4, M6, M8 conical washers | hole 3.2, 4.3, 6.4, 8.4 mm; all are dished <!-- src: hardware-bom.md S15, S19, J13, J14 --> | no spring in the joint |
| M10 nut 8 mm and 5 mm high | calipers | the 8 mm one doesn't fit under the SB175 |
| M10 bolt, 16 and 15 mm head | 16 mm plain hex is for the double fuse block; 15 mm with a toothed flange for the single one | the wrong head doesn't sit in its pocket |

**Check:** 22 labelled bags lie empty in front of you.

![The look-alike screws side by side, with a ruler](fig/lookalikes.png)

### 4.2 Already here: cells, inverter, shunt
*now · 20 min · live: each cell's two studs, 3.2 V, no fuse*

| Code | Part | Need | How to recognise it | Check | Goes to |
|---|---|---|---|---|---|
| [CELL] ×8 | EVE LF105 cells with welded M6 studs, two M6 nuts each | 8 | flat bricks about 130 × 36 × 200 mm, two studs on top, a round vent between | section 5 has all cell checks. Here: 8 cells, 16 nuts, no dent, no wet spot | 5 |
| [INV] ×1 | Inverter MEAN WELL NTS-400P-112 | 1 | 186 × 100.5 × 34 mm (±1), 0.75 kg, open board under a metal cover <!-- src: NTS-400P spec p.6 --> | label ends in **-112**; two red and two black DC contacts at one end; small bag with three short mating leads | 8 |
| [SHUNT] ×1 | Tesla shunt, part 1016792-00-C | 1 | copper bar 83.5 × 35 × 3.2 mm with a hole near each end and a small board on it <!-- src: tesla-shunt.md, own measurements --> | ⚠️ every size here is our own measurement: measure bar thickness, both holes (an M8 bolt passes) and the 53.5 mm between them | 8 |

1. Cover the studs of every cell but the one in your hand.
2. Do the table's checks. Write the inverter's serial number on the record sheet.

**Check:** 8 cells, 16 M6 nuts, one inverter, one shunt.
**If it's wrong:** cell damage: section 5. Shunt holes more than 0.5 mm from 53.5 apart: stop, the minus rail was drawn to that number.

### 4.3 Newark: relay, inlet, two torque screwdrivers
*2 to 6 business days after ordering · 20 min · live: nothing*

| Code | Part | Buy / need | How to recognise it | Measure | Goes to | If wrong |
|---|---|---|---|---|---|---|
| [RLY] ×1 | Relay TE V23134-B1052-C642 (TE part number 3-1393303-4) | 1 / 1 | black or grey cube 25.9 × 25.9 × 24.9 mm with a metal ear, four flat tabs marked 30, 87, 85, 86 <!-- src: TE V23134-F4 sheet --> | tabs 6.3 mm wide, 0.8 thick; four tabs, not five | 8, then 11 | a 4.8 mm tab or a fifth tab: wrong type, send back |
| [P13a] ×1 | Mains inlet Schurter 3-144-633 (type 6100-3) | 1 / 1 | black, three flat pins inside, flange with two screw holes, three solder tabs | screw holes 40.0 mm apart (±0.2) <!-- src: Schurter 6100-3 sheet --> | 8, then 6 and 12 | push-on tabs instead of solder tabs also work if the size fits |
| – | Torque screwdriver MP014810 | 1 | about 180 mm long, 36 mm thick, scale 0.1 to 1.2 | turns to 0.4 and 1.2 | 3 | scale 1 to 6: that is the other one |
| – | Torque screwdriver MP014811 | 1 | about 195 mm long, scale 1 to 6 | turns to 1.6 and 5.0 | 3 | swap; the maker's lead time was 26 weeks |

<!-- src: other-shops.md section 2 -->

1. Do the table's checks.
2. **Measure the relay's tabs now, before any push-on is crimped.** TE's drawing says 6.3 × 0.8 mm, but nobody has measured this relay. Step 6.1a has the table for your readings. <!-- src: TE Power Relay F4 dimension drawing; 06-cables 6.1a -->

**Check:** calipers read 6.2 to 6.4 mm wide and 0.75 to 0.85 mm thick on each of the relay's four tabs.
**Stop if:** a tab has another size. Crimp nothing for the relay, and tell the vendor before cable C05 is made.

### 4.4 DigiKey: the largest parcel
*about a week ⚠️ · 75 min · live: nothing*

**Why:** 61 kinds of parts in small bags with printed numbers. The bag's label is the only sure sign for the electronic ones, so nothing leaves its bag.

**Big parts**

| Code | Part | Buy / need | How to recognise it | Measure or look | Goes to |
|---|---|---|---|---|---|
| [P5] ×1 | Contactor Sensata GV141BAX | 1 / 1 | round can, 59.9 mm across, two studs, red and black lead, 0.44 kg <!-- src: Sensata GV14 sheet --> | label says GV141BAX; two flanged M8 nuts in the box, flange at most 18.5 mm across; leads about 380 mm | 8 |
| [P11a] ×1 | SB175 housing, grey | 1 / 1 | grey double plug body, marked for 175 A | grey, not another colour: colours don't mate with each other | 9 |
| [P11b] ×2 | SB175 contact with 1/4-20 stud | 2 / 2 | silvered nose with a threaded stud and a D-shaped shoulder | stud 25.4 mm long, thread clean; both the same | 8, then 9 |
| [P13b] ×1 | Outlet Qualtek 738W-X2/35 | 1 / 1 | black three-hole North American outlet that snaps in | label and size; snaps on both sides whole | 8, then 6 and 12 |
| [P15] ×1 | Wall cord, 2.0 m | 1 / 1 | wall plug at one end, three-slot socket at the other | plug has three pins, jacket says 18 AWG | 8, 13 |
| [P16a] ×1 | Antenna PRO-EX-348 | 1 / 1 | stub, 12 mm across, 28 mm long <!-- src: lid-parts.md, Abracon sheet --> | centre is a **socket**, thread inside (that is RP-SMA male) | 8, then 12 |
| [P16b] ×1 | Antenna cable, 300 mm | 1 / 1 | thin coax, tiny push-on plug at one end, threaded jack at the other | length 295.5 to 304.5 mm; the jack's centre is a **pin** | 8, then 11 |
| [P16c] ×4 | Nylon shoulder washers | 4 / 2 | white, hat-shaped | shoulder 7.87 mm, outside 11.13 mm <!-- src: digikey.md P16 washers --> | 12 |

**Standoffs, spacers, ties**

| Code | Part | Buy / need | Length | How to recognise it | Bag |
|---|---|---|---|---|---|
| [M5] ×5 | M4 standoff, steel, one end threaded stud | 5 / 4 | **24 mm** body, 9.5 mm stud | magnetic, 6 mm hex | DECK 1 |
| [M5b] ×4 | M4 standoff, aluminium | 4 / 0 to 4 | **22 mm** body, 9.5 mm stud | not magnetic, very light | DECK 1, fallback |
| [D1] ×6 | M4 standoff, nylon, thread at both ends | 6 / 5 | 25 mm | 6 mm hex | BAY |
| [D4] ×5 | M4 standoff, nylon with brass thread | 5 / 4 | 50 mm | brass visible in both ends, 8 mm hex | DECK 2 |
| [D6] ×5 | M3 standoff, all nylon | 5 / 4 | 45 mm | 5.5 mm hex. Run a steel M3 × 8 in by hand from each end: at least 13 turns <!-- src: README step 9 --> | CONTROL BOARD |
| [S7] ×5 | M3 standoff, brass, one end threaded stud | 5 / 4 | 10 mm body, 6 mm stud | silver colour, 5.5 mm hex | LED BOARD |
| [S8] ×10 | Nylon spacer, round, no thread | 10 / 8 | 3 mm | outside 4.75 mm; an M3 screw drops through | LED BOARD 4, INVERTER 4 |
| [BS2] ×6 | Aluminium spacer, round, no thread | 6 / 4 | 31.75 mm | outside 5.9 mm; an M4 screw drops through | PARKING |
| [D7] ×10 | Nylon screw M3 × 8, pan head | 10 / 7 | 8 mm under the head | light, cross recess | CONTROL BOARD |
| [C5] ×50 | Cable ties, 100 mm | 50 / 18 | | | cables |
| [C1] ×10 | Solder sleeves CWT-9002 | 10 / 2 | | clear tube with a ring of solder in the middle | 9 |

<!-- src: digikey.md; hardware-bom.md rows M5, M5b, D1, D4, D6, S7, S8, F2 -->

**Terminals and wire, for section 6**

| Code | Part | Buy | How to recognise it |
|---|---|---|---|
| [W1] ×11 | Ring PN18-6R-C | 11 | red sleeve, small hole: M3 screw passes, M4 doesn't |
| [W2] ×10 | Ring PN18-8R-C | 10 | red sleeve, 4.3 mm hole: M4 passes |
| [W4] ×9 | Ring PN10-56R-D | 9 | yellow, large hole: M8 passes |
| [W20] ×3 | Ring PN10-8R-L | 3 | yellow, M4 hole. [W2] has the same hole but a red sleeve |
| [W6] ×8 | Push-on DNF10-250FIB-D | 8 | yellow, fully covered, fits a 6.3 mm tab |
| [W7] ×3, [W8] ×3 | Powerpole housings | 3 red, 3 black | red says 1327, black 1327G6 |
| [W9] ×7 | Powerpole contacts, loose | 7 | silver, open barrel |
| [W11] ×1 | Right-angle C13 plug | 1 | three-slot socket with a cord coming out sideways, red lock slide |
| [W12] ×1, [W13] ×1 | Heat-shrink with glue, 1/4 in and 3/8 in | 1.2 m each | glue visible inside; 6.4 and 9.5 mm across |
| [W14] ×1 | Heat-shrink without glue, 1/4 in | 1.2 m | thin wall, dry inside |
| [W15] | 22 AWG green/yellow | 3 ft | thinnest wire |
| [W16a], [W16b] | 18 AWG black, white | 3 ft each | |
| [W17] | 18 AWG green/yellow, silicone | 9 ft | very soft |
| [W18], [W19] | 10 AWG red, black | 7 ft, 5 ft | 3.05 to 4.0 mm over the insulation, or it doesn't fit its push-on <!-- src: home-build-buy-list.md --> |

3 ft is 0.91 m, 5 ft 1.52 m, 7 ft 2.13 m, 9 ft 2.74 m. Measure each wire before you put it away.

**Electronic parts, for section 7. Leave them in their bags**

| Code | Part | Buy / need | Check |
|---|---|---|---|
| [NTC] ×15 | Thermistors 10 kΩ, 0603 | 15 / 10 | bag number NCU18XH103F6SRB |
| [H202] ×1 | Header, 8 pins in two rows | 1 / 1 | count the pins |
| [H203] ×2 | Header, 6 pins | 2 / 2 | count the pins |
| [H204] ×3 | Header, 2 pins | 3 / 3 | |
| [H205] ×2 | Header, 4 pins in two rows | 2 / 2 | one for each board |
| [CLIP] ×4 | Fuse clips | 4 / 4 | end stops not bent |
| [F201] ×3 | Glass fuse **5 A** | 3 / 1 | rating on the metal cap |
| [F202] ×3 | Glass fuse **2 A** | 3 / 1 | rating on the metal cap. Never mix with the 5 A |
| [Q1001] ×4 | DMN61D8L-7 | 4 / 2 | bag number; top mark 1D8 |
| [Q1101] ×4 | SZNUD3124LT1G | 4 / 2 | bag number; top mark JW6. Same body as the one above: keep the bags apart |
| [K1101] ×3 | Relay EE2-5TNUH-L | 3 / 1 | number printed on top |
| [RBLEED] ×1 | 100 kΩ, 2512 | 1 / 1 | meter: 99 to 101 kΩ |
| [LEDF1] ×1 | Fuse 0680H5000-05 | 1 / 1 | meter: under 1 Ω |
| [R1K] ×10 | 1 kΩ | 10 / 5 | meter: 990 to 1,010 Ω |
| [LED14] ×3 | Red LED WP7113ID14V, for 14 V | 3 / 2 | round, 5 mm; the long leg is + |
| [R12] ×1 | 12 Ω, 50 W, metal body | 1 / 1 | meter: about 12 Ω |
| [R91] ×2 | 91 Ω, 3 W | 2 / 1 | meter: about 91 Ω |
| [C47] ×1 | Capacitor 4,700 µF, 25 V | 1 / 1 | stripe marks minus |
| [R47] ×1 | 4.7 Ω, 10 W | 1 / 1 | meter: about 4.7 Ω, after subtracting the leads |
| [C470] ×1 | Capacitor 470 µF, 25 V | 1 / 1 | stripe marks minus; the small one of the two |
| [R100K] ×2 | 100 kΩ, with wires | 2 / 1 | meter: 99 to 101 kΩ |
| [R10K] ×2 | 10 kΩ, with wires | 2 / 1 | meter: 9.9 to 10.1 kΩ |
| [R100] ×2 | 100 Ω, with wires | 2 / 1 | meter: 99 to 101 Ω |
| [R2M2] ×2 | 2.2 MΩ | 2 | meter: 2.18 to 2.22 MΩ, fingers off |
| [C01H] ×1 | 8-way plug housing, two rows of four | 1 | only used if the shunt cable has Tesla's plug |
| [C01T] ×10 | crimp contacts for it | 8 / 2 | the same |

The small ESP32-S3 board is for practising with the firmware. It isn't part of the pack.

The bag with five 0603 fuses, MFU0603FF00500P500, is for repairs of the flex only. Nothing in this plan fits them. <!-- src: digikey.md Flex -->

1. Sort the bags into these five groups.
2. Do the checks. Measure resistors through the opened bag's mouth and put them back.

**Check:** 65 lines on the slip, 65 ticks. Without the optional practice board: 64. <!-- src: digikey.md, cart of 29 Dec -->
**If it's wrong:** no spares exist for the contactor, the two SB175 contacts, the housing, the outlet, the wall cord, the antenna and its cable, the C13 plug and the 100 kΩ resistor. A fault there means a new order.

### 4.5 Defender and Fisheries Supply: fuse blocks and fuses
*leaves the shop in 1 to 2 days · 20 min · live: nothing*

| Code | Part | Buy / need | How to recognise it | Check | Goes to | If wrong |
|---|---|---|---|---|---|---|
| [P7] ×1 | Fuse block Blue Sea 5191 | 1 / 1 | one stud, 61.9 mm long, a hole for an M10 bolt <!-- src: lid/contactor docs; Blue Sea 5191 --> | supplied nut is in the bag and runs down by hand | 8, then 11 | keep the supplied nut: the stud's thread isn't confirmed as M8 ⚠️ |
| [P8] ×1 | Double fuse block Blue Sea 2151 | 1 / 1 | two studs, 88.5 × 20 mm; **turn it over: under the two studs there must be only plastic, no bare metal** <!-- src: worst_gaps17.py SEEN: the model has the stud ends 1 mm above the + rail --> | two supplied nuts | 8, then 9 | bare metal under a stud: stop and ask, it would touch the + rail and go round that fuse |
| [P9a] ×1 | Fuse **250 A**, Blue Sea 5189 | 1 / 1 | small cube with a hole through it | 250 printed | 8, then 12 | |
| [P9b] ×1 | Fuse **50 A**, 5177 | 1 / 1 | same body | 50 printed | 8, then 11 | |
| [P9c] ×1 | Fuse **30 A**, 5175 | 1 / 1 | same body | 30 printed | 8, then 11 | |

1. Check the numbers, run each nut down its stud by hand and take it off again.
2. Leave the plastic covers in the box. None is fitted. <!-- src: README step 5 -->

**Check:** three fuses with three different numbers, three supplied nuts.
**If it's wrong:** there are no spare fuses: that was your decision, since shipping takes about 2 days. A blown one stops the build that long. <!-- src: hardware-bom.md F1 to F3 -->

### 4.6 TRC: the charger
*10 min · live: nothing, don't plug it in yet*

| Code | Part | Buy / need | How to recognise it | Check | Goes to |
|---|---|---|---|---|---|
| [CHG] ×1 | Charger MEAN WELL NPB-360-12TB | 1 / 1 | 182.7 × 96 × 49 mm, 1.3 kg, honeycomb ends <!-- src: NPB-360 spec --> | label says **-12TB**. One end: rocker switch and mains inlet. Other end: two screw terminals V+ and V−, a small slide switch, two small trimmers | 8 |

1. Shake it gently beside your ear: nothing rattles.
2. Measure height and width. Taller than 50 mm: write it down, because the control board's screws pass 0.5 mm above it. <!-- src: README step 9 -->

**Check:** the label reads NPB-360-12TB. A "-12XLR" or "-12AD1" has a cable instead of terminals and doesn't fit.

### 4.7 Forces: the M6 rods
*10 min · live: nothing*

| Code | Part | Buy / need | How to recognise it | Check | Goes to |
|---|---|---|---|---|---|
| [P19] ×10 | Threaded rod M6, 1 m, DIN 975 | 10 / 2 | long stainless rods in a tube | marked or listed as **A4-70**; a new M6 nut runs over the whole length by hand | 9 |

**Why it must be A4-70:** the design counts on 700 MPa. Ordinary stainless rod has 483 MPa. <!-- src: other-shops.md section 4 -->

1. Pick the two straightest: roll them on a table.
2. Run a nut along both. A dent in the thread shows at once.

**Check:** two rods roll without wobble, nut runs freely. One gives three pieces of 324.5 mm, so two rods make the four, and eight rods are spare.
**If it's wrong:** no strength mark anywhere: ask the shop to confirm A4-70 in writing before you clamp the cells with it.

### 4.8 McMaster: washers, bolts, bumpers, two tools
*25 min · live: nothing*

| Code | Part | Buy / need | How to recognise it | Measure | Bag or section |
|---|---|---|---|---|---|
| [J5] ×2 | Hex bolt M10 × 25 | 2 / 1 | largest bolt | head **16 mm** across flats, 6.4 high. A 17 mm head doesn't enter its pocket | POWER BAY |
| [J13] ×25 | Disc spring M6 | 25 / 3 | dished | hole 6.4, outside 14 mm | POWER BAY |
| [J14] ×10 | Disc spring M8 | 10 / 2 | dished, thickest | hole 8.4, outside 18 mm | POWER BAY |
| [S15] ×100 | Conical washer M3 | 100 / 5 | dished, tiny | hole 3.2, outside 7 mm | EARTH |
| [S19] ×25 | Conical washer M4 | 25 / 3 | dished | hole 4.3, outside 9 mm | EARTH STUDS, MINUS RAIL |
| [M6] ×50 | Shim ring, 0.5 mm | 50 / 12 | flat | 4 × 8 mm, 0.45 to 0.50 thick | DECK 1 |
| [M6b] ×50 | Shim ring, 0.2 mm | 50 / as needed | flat, bends easily | 0.16 to 0.20 thick | DECK 1, fallback |
| [S2] | Thin nut M4, zinc-plated steel | 1 pack / 2 | magnetic | 7 mm hex, 2.2 high | EARTH STUDS |
| [S9] ×25 | Fan screw M5 × 10 | 25 / 4 | coarse thread, blunt tip, cross recess | 10 mm under the head | FAN |
| [S14] ×100 | Button head M3 × 4 | 100 / 4 | shortest screw of all | 3.76 to 4.24 mm, reject longer | EARTH, WALLS |
| [P20] ×50 | Side bumper, black, square | 50 / 4 | 12.7 mm square, sticky back | | 9 |
| [P21] ×144 | Dome bumper, clear | 144 / 2 | sheet of small domes | | 11 |
| [P22] ×1 | Rubber edge trim, 10 ft | 1 / 1 | U-shaped strip | grips a 1.6 mm sheet: try it on the lid's edge later | 11 |
| – | Round file 1/4 in | 1 | no handle | 6.35 mm at the thickest | 3 |
| – | Deep socket 7 mm | 1 | 50 mm long | fits [S2] | 3 |
| – | Socket 7/16 in, 1/4 in drive | 1 | must be the **deep** one, about 51 mm long | drop an SB175 contact's stud into it: it goes in at least 18 mm | 3 |

<!-- src: other-shops.md section 5; hardware-bom.md J5, J13, J14, M6, M6b, S2, S9, S14, S15, S19 -->

**Check:** 16 lines on the slip. The M10 bolt's head reads 15.7 to 16.0 mm.
**If it's wrong:** a short 7/16 in socket (22 mm long) came: it bottoms on the stud. Exchange it for 5543A76, or buy a deep one locally.

### 4.9 Bolt Depot: screws, nuts, washers
*ships from 26 Dec · 50 min · live: nothing*

| Code | Part | Shop no. | Buy / need | Key measure | Bag |
|---|---|---|---|---|---|
| [J1] ×2 | Flange bolt M8 × 20, toothed flange | 17567 | 2 / 1 | 13 mm hex | POWER BAY |
| [J2] ×2 | Flange bolt M10 × 20, toothed flange | 17572 | 2 / 1 | 15 mm hex | POWER BAY |
| [J3] ×2 | Hex bolt M8 × 25 | 5982 | 2 / 1 | 13 mm hex, thread to the head | POWER BAY |
| [J4] ×2 | Hex bolt M6 × 20 | 5965 | 2 / 1 | 10 mm hex, thread to the head | POWER BAY |
| [J6] ×4 | Nut M8 | 4778 | 4 / 2 | 13 mm, 6.5 high | POWER BAY |
| [J7] ×2 | Nut M10 | 4779 | 2 / 1 | 17 mm, **8 high** | POWER BAY |
| [J8] ×2 | Thin nut M10 | 13574 | 2 / 1 | 17 mm, **5 high** | POWER BAY |
| [J9] ×3 | Nut M6 | 4776 | 3 / 1 | 10 mm, 5.2 high | POWER BAY |
| [J10] ×4 | Washer M8 | 4518 | 4 / 2 | | POWER BAY |
| [J11] ×23 | Washer M6 | 4516 | 23 / 16 | outside 12 mm, 1.4 to 1.8 thick | MODULE 16 |
| [J15] ×4 | Washer 1/4 in | 2947 | 4 / 2 | outside 15.9 mm | POWER BAY |
| [J16] ×4 | Nylon lock nut 1/4-20 | 2554 | 4 / 2 | 7/16 in hex, 7.6 to 8.3 high; an M6 bolt doesn't fit | POWER BAY |
| [M1] ×20 | Split washer M6 | 4813 | 20 / 16 | | MODULE |
| [M2] ×10 | Nylon lock nut M6 | 4795 | 10 / 8 | 10 mm, 6 high | MODULE |
| [M3] ×6 | Button head M4 × 20 | 6626 | 6 / 4 | 2.5 mm key | MODULE |
| [M4] ×15 | Thin nut M4, stainless | 13570 | 15 / 8 | 7 mm, 1.95 to 2.20 high | MODULE |
| [M7] ×6 | Button head M4 × 12 | 6624 | 6 / 5 | 2.5 mm key | DECK 1 4, RELAY 1 |
| [D2] ×11 | Nylon pan head M4 × **12** | 21905 | 11 / 9 | | DECK 2 AND BAY |
| [D3] ×10 | Nylon pan head M4 × **10** | 21903 | 10 / 8 | | DECK 2 AND BAY |
| [D5] ×31 | Washer M4 | 4514 | 31 / 26 | 0.8 thick | PLATES 14, DECK 2 8, PARKING 4 |
| [D9] ×8 | Button head M3 × 8 | 7219 | 8 / 5 | 2.0 mm key | INVERTER 4, CONTROL BOARD 1 |
| [D10] ×11 | Button head M3 × 5 | 18787 | 11 / 8 | | FLEX 5, CHARGER SIDES 2, EARTH 1 |
| [D11] ×4 | Button head M3 × 16 | 7222 | 4 / 2 | | CHARGER FEET |
| [D12] ×5 | Nylon lock nut M3 | 4792 | 5 / 2 | 5.5 mm | CHARGER FEET |
| [S1] ×20 | Button head M4 × 6 | 6620 | 20 / 15 | | PLATES 14, MINUS RAIL 1 |
| [S4] ×8 | Button head M3 × 6 | 7218 | 8 / 6 | | LID |
| [S5] ×12 | Washer M3 | 4513 | 12 / 8 | | LID 6, INVERTER 2 |
| [S6] ×6 | Button head M3 × 12 | 7221 | 6 / 4 | | LED BOARD |
| [S10] ×4 | Button head M3 × 10 | 7220 | 4 / 2 | | INLET |
| [S11] ×4 | Split washer M3 | 4810 | 4 / 2 | | INLET |
| [S12] ×4 | Nut M3 | 4773 | 4 / 2 | 5.5 mm | INLET |
| [BS3] ×4 | Button head M4 × 40 | 6630 | 4 / 4 | longest M4 | PARKING |
| – | Anti-seize, brush-top can | 18793 | 1 | | 3 |

<!-- src: other-shops.md section 6; hardware-bom.md -->

1. Sort by thread first (M3, M4, M6, M8, M10, 1/4 in), then by length.
2. Measure **one** of each length. Look over the rest beside it.
3. Fill the bags from 4.1. Close each one.

**Check:** 33 lines on the slip, 33 rows here.
**If it's wrong:** no spare for [BS3]: four bought, four needed. Any M4 screw between 36 and 40 mm long replaces it. A missing M3 or M4 screw also comes from a local shop; it must be stainless with a button head of the same length.

### 4.10 Local shops: tools and supplies
*one trip · 90 min with the trip · live: nothing*

| Shop | Take | Check in the shop |
|---|---|---|
| Princess Auto | torque wrench; metric tap and die set; 1/4 in sockets 4 to 12 mm; 3/8 in deep socket set; 16 mm socket; socket adapters; hex-shank adaptors; hex bits 1.5 to 6 mm; safety glasses; black tape; cutting fluid; 5-minute epoxy; abrasive pads | wrench says 20 to 200 in-lb; tap set has **M3 × 0.5** and **M4 × 0.7**; deep set has 10, 13 and 17 mm; see whether the small socket set has 5.5 mm |
| KMS Tools | Loctite **243** (blue, 6 ml); spare tap M3 × 0.5 | 243, not 242 or 271 |
| Home Depot | Ox-Gard, 1 oz | |
| London Drugs | isopropyl alcohol **99 %**, 500 ml | not the 70 % |

<!-- src: other-shops.md sections 7 to 10 -->

1. Take the list from step 3.2 along: the scale, and PH1 and PH2 bits if yours are missing, are sold in the same shops.
2. Try the 10 and 13 mm deep sockets on the adaptor and wrench before you leave the shop.

**Check:** every line of the table is in the bag.

### 4.11 SendCutSend: count and look
*from 5 Jan · 75 min · live: nothing*

**Why:** 37 pieces under 22 codes, and some can only be told from their neighbour by one corner. A wrong part has to be cut again, so find it on the first day.

1. Unpack on a blanket. Leave protective film on until section 9.
2. Lay every part on its picture. Tick it off here.
3. Measure the two sizes. For flat parts the limit is ±0.3 mm ⚠️ (my limit, looser than the shop's own). For bent parts the size given is that of the flat sheet, so it is only a guide to which part it is.
4. Look for scratches through the paint, bent corners and copper with dents. Photograph each fault.

**Painted aluminium**

| Code | Part | Flat size, mm | Thick, mm | Bends | Threads and inserts | How to recognise it |
|---|---|---|---|---|---|---|
| [X1] ×1 | Body half A, gloss red | 446.7 × 434.4 | 1.6 | 12: 8 at 90°, 4 at 30° | 8 M4 threads; **4** pressed M3 nuts, heads on the inner face | the larger half |
| [X2] ×1 | Body half B, gloss red | 364.6 × 386.4 | 1.6 | 10: 6 at 90°, 4 at 30° | 6 M4 threads; **5** pressed M3 nuts, heads on the inner face | the smaller half |
| [X3] ×1 | Lid, gloss red | 340.2 × 237.7 | 1.6 | 6 at 30° | **1** M4 stud, points inward, its head flush outside | five openings: inlet, outlet, plug, button, antenna |
| [X4] ×1 | Front plate, matte black | 190.0 × 420.6 | 3.2 | none | **1** M4 stud, points inward, head flush outside | all small holes the same size; handle slot |
| [X5] ×1 | Rear plate, matte black | 190.0 × 420.6 | 3.2 | none | **2** pressed M3 nuts, heads on the inner face | a patch of 76 larger holes for the fan |
| [X8] ×2 | Charger brackets, bare | 14.0 × 39.0 | 1.6 | 1 at 90° | none | small angle, a slot in each leg |

**Bare aluminium, plastic and glass-fibre board**

| Code | Part | Size, mm | Thick, mm | Holes to look for | How to recognise it |
|---|---|---|---|---|---|
| [X6] ×2 | Module end plates | 158.0 × 199.3 | 8 | 4 rod holes 6.5; 4 M3 threads; 8 hexagon pockets | the only thick aluminium; both the same |
| [X7] ×1 | Floor under the cells | 323.3 × 131.8 | 3.2 | 2 holes 4.5, slots, open forks at the ends | longest glass-fibre board |
| [X9] ×1 | Deck 1 | 312.0 × 158.0 | **6.35** | two large windows, 13 round holes | the only thick glass-fibre board |
| [X10] ×1 | Deck 2 | 269.5 × 113.0 | 3.2 | 4 pilot holes 2.5 for the inverter, 12 others | |
| [X11] ×1 | Bay plate | 305.5 × 104.0 | 3.2 | three hexagon pockets, a cut-out with two round bays, a 9.7 × 3.9 slot in a tongue at the front | long board with one big corner missing |
| [X23] ×1 | G10 key | 51.5 × 25.9 | 3.2 | none | small stepped piece with one tab: goes beside the main fuse block |
| [X12] ×1 | Film over the cell tops | 290.9 × 130.4 | 0.25 | 16 round windows, 8 rectangular ones | clear film with holes |
| [X13] ×13 | Films between the cells | 130.3 × 195.5 | 0.25 | none | plain rectangles; 9 used, 4 spare |
| [X22] ×1 | Diffuser, white acrylic | 163.6 × 264.9 | 3 | 4 holes 3.4 | white, in paper or film |

**Copper, 3.2 mm thick, bare**

| Code | Part | Flat size, mm | Bends | Holes | How to recognise it |
|---|---|---|---|---|---|
| [X14] ×2 | Series bar A | 134.8 × 25.5 | none | 1 round, slots, 1 small hole with M3 thread | **one corner cut off** |
| [X15] ×1 | Series bar B | 134.8 × 25.5 | none | the same kind | **four square corners** |
| [X16] ×1 | Pack bar + | 60.1 × 105.7 | 2, a Z | 1 of 10.5, 1 M3 thread | hole for an **M10** bolt |
| [X17] ×1 | Pack bar − | 118.1 × 50.0 | 2, a Z | 1 slot 8.6 × 9.8, 1 M3 thread | slot for an **M8** bolt |
| [X18] ×1 | + rail | 151.0 × 37.5 | none | 8.6, 10.5, one D-shaped | longest bar |
| [X19] ×1 | − rail | 53.6 × 34.0 | none | 8.6, one M4 thread, one D-shaped | short, D-shaped hole |
| [X20] ×1 | In-bar | 29.5 × 56.0 | none | 8.6, 6.6 | smallest bar |
| [X21] ×1 | Z-strap | 41.0 × 81.1 | 2, a Z | 8.6, 6.4 | small Z; its two ends are 27.3 mm apart in height |

<!-- src: versions/v17-option-d/bom.md (sizes, bends, inserts); DXF hole counts measured 24 Dec; features17.py -->

**Which way the bends must go**

A part bent the wrong way is the mirror image of the right one and fits nowhere.

- **Body halves:** with the pressed nuts' round heads facing you, you look into the inside of the case, and the walls come toward you.
- **Lid:** the stud and the slanted edges point the same way, into the pack.
- **Pack bars and Z-strap:** hold each beside its picture, in the same position. Both the step and the holes must match. If only a turn over makes the holes match, the bend is wrong.
- **Pack bars:** the step between the two ends is 59.0 mm. <!-- src: features17.py Z joggle -->

![The 22 parts, each with its code, at one scale](fig/scs-parts.png)
![Pack bars and strap, right way round, with the step marked](fig/scs-bent-copper.png)

**Check:** 37 pieces under 22 codes: 24 plates and bars, 13 films between cells. Bends and inserts counted.
**If it's wrong:** missing insert, wrong bend, wrong size: photograph it and ask SendCutSend for a new one the same day. A shallow scratch on the red is only looks; paint gone down to metal inside the case is harmless; paint gone outside gets a dab of paint.
**Stop if:** a pressed nut or stud turns or wobbles between two fingers. Don't use the part.

### 4.12 SendCutSend: try them against the bought parts
*after 4.3 to 4.6 and 4.11 · 80 min · live: nothing. No cell in the room*

**Why:** these are the places where a drawn hole meets a bought part. Each was drawn from a maker's sheet or scaled from a picture, and the paint makes openings smaller.

Nothing is tightened here, nothing is snapped in. The outlet is single: ⚠️ whether it survives being pulled out again isn't known.

| No. | Part and place | Against | How | Good | If not |
|---|---|---|---|---|---|
| 1 | Lid, outlet opening | [P13b] | calipers, both ways | 24.5 to 24.7 mm <!-- src: Qualtek drawing 24.5 +0.2/0 --> | smaller: scrape the paint off the edges with a file |
| 2 | Lid, sheet at the outlet | same | calipers | 1.70 to 1.97 mm; the outlet takes 2.0 at most <!-- src: README 17 (a) --> | thicker: scrape the inside face where the latches sit |
| 3 | Lid, inlet opening and screw holes | [P13a] | offer it up from inside, two M3 screws through | drops in, both screws pass | file the opening, never the holes first |
| 4 | Lid, plug opening | [P11a] | slide the housing through | passes with about 1 mm each side <!-- src: README "SB175 has no bracket" --> | file the tight side |
| 5 | Lid, antenna hole | [P16c] | a washer from each face | both shoulders enter; hole 8.3 less paint, shoulder 7.87 | open it with a round file, a little at a time |
| 6 | Lid on the case halves | [X1], [X2] | rest it on, screws not tightened | six screw holes over six pressed nuts | don't bend by force: stop and ask |
| 7 | Front and rear plate on the halves | [X4], [X5] | an M4 screw into two threads per plate | holes line up. **A stiff thread is paint: clean it in section 9, don't force it** | a plate off by more than 1 mm: ask |
| 8 | Rear plate, fan holes | the fan (comes with cable C09) or calipers | centre to centre 71.5 mm both ways | the fan's holes line up | drill a hole larger, not more than 1 mm |
| 9 | Charger brackets | [CHG], bag CHARGER SIDES | screw each loosely to the charger's side | screw meets its thread, foot is level with the charger's bottom. ⚠️ the height of the side holes was scaled from a photo | the slot gives a little; more than that: ask |
| 10 | Deck 1, bracket slots | charger with brackets | set it on deck 1 | a screw passes both feet | loosen the brackets, shift, try again |
| 11 | Deck 2, four pilot holes | [INV] | lay the inverter over them | all four centres show in its holes. The pattern is 174.6 × 88.5 mm, MEAN WELL draws 88.6 <!-- src: NTS-400P spec p.6; DXF --> | don't tap: mark the true centres and ask |
| 12 | Bay plate, contactor cut-out | [P5] | set the studs through from below | both studs in their round bays; the flanged nuts turn freely there | measure the flange: at most 18.5 mm in the 19 mm bay |
| 13 | Bay plate, hexagon pockets | [J3], [J4], [J5] | drop each bolt head in | sits flat, doesn't turn | head too wide: wrong bolt (M10 must be 16 mm) |
| 14 | + rail and − rail, D-shaped holes | [P11b] | push a contact through | goes in one way only, doesn't turn | one light file stroke on the flat, not more |
| 15 | − rail and pack bar − | [SHUNT] | lay the shunt on, an M8 bolt through each end | both bolts drop in | write the error down and ask |
| 16 | + rail | [P7], [P8] | lay the blocks on, bolts through | M10 bolts drop in | |
| 17 | In-bar and + rail | [P5] | over the contactor's studs | flat on both, studs 26.7 mm apart <!-- src: Sensata GV14 sheet --> | |
| 18 | End plates | a cut rod, [M4] | rod through all four holes; a nut in each pocket | rod slides; nut sits level or 0.07 mm proud at most <!-- src: README 0c --> | proud: file the nut's corner |
| 19 | Diffuser | LED board | lay it on, a screw through each corner | four holes line up | |
| 20 | Lid, outlet opening | the white 6-way plug of [V16], when it's here (4.14), and one loose ring [W2] | pass both through from outside | both go through: the plug is 23.7 × 10.5 mm <!-- src: README 17 (a) --> | file the paint off the edges, as in row 1 |

1. Work down the table. Write the measured value beside the row.
2. Put each bought part back into its bag at once.

The bars' slots aren't tried on the real cells here: bare copper and charged cells meet for the first time in section 10, step by step.

**Check:** 20 rows with a tick or a number. Row 20 may wait for the vendor's cables.
**If it's wrong:** "ask" means: photograph it with the calipers on it and put it on the list for the design agent before section 9. A filed hole can't be undone.

### 4.13 The three boards
*LED boards and flexes arrived 28 Dec, control board about 11 Jan ⚠️ · 25 min · live: nothing*

| Code | Part | Buy / need | How to recognise it | Look at | Goes to |
|---|---|---|---|---|---|
| [LED] ×5 | Front LED board | **2 with parts on**, 3 bare / 1 | 160.0 × 264.9 mm, LEDs on one face only | LEDs all there, none crooked. Two places on the back are **empty on purpose**: plug and fuse. You solder them | 7 |
| [FLEX] ×5 | Flex with five sense rings | 5 / 2: one for the pack, one for the bench | long yellow film with five gold rings | no kink, no crack, rings bright. **Bare on purpose**: you solder five thermistors | 7 |
| [BMS] ×5 | Control board | 5, all with parts on / 1 | black, 213.4 × 65 mm, maybe with a 5 mm break-off strip on each long edge | parts all there. **Left off on purpose:** relay K1101, plugs, fuse clips and a few parts from the DigiKey bag | 7 |

<!-- src: board files Edge.Cuts; lanes/pcb/bms/hw/fab-notes.md; led/revc/fab-notes.md; flex/hand/README.md -->

1. Touch a grounded metal case before you open an antistatic bag.
2. Count: 5 control boards with parts, 2 LED boards with parts, 3 bare LED boards, 5 bare flexes. Write it on the record sheet. They come in two parcels. The LED boards and flexes arrived on 28 December: count them now, 5 and 5: ____ ____. One LED board with parts passed its test on 28 December; the second can be tested straight away, 7.3a. <!-- pcb 2428; pcb 2354: one assembled LED board and one flex seen on the photos, count not confirmed --> The control boards follow about 8 January ⚠️. <!-- pcb 2170 -->
3. Hold boards by the edge. Photograph both faces.
4. Don't bend the flex and don't lay it on the copper bars.

**Check:** meter on ohms, control board without anything plugged in: B+ to GND isn't a short. Section 7 has the full list with limits.
**If it's wrong:** a missing or crooked part: photograph it and write to the board's maker with the photo. Don't repair before they answer.

### 4.14 The vendor's eight cables
*date open ⚠️: not ordered on 24 Dec · 40 min · live: nothing*

**Why:** these carry the plugs you can't crimp at home. A swapped pin is found here with a meter in a minute.

| Code | Cable | Plug on the control board's side | Other end | Length, mm | Continuity to check |
|---|---|---|---|---|---|
| [V02] ×1 | C02 board power | 6-way, pins 2, 4, 6 used | three rings for M8 | red 162 to 167, orange 150 to 155, black 380 to 390 | 2 to red, 4 to orange, 6 to black |
| [V04] ×1 | C04 contactor coil | 2-way | two tinned ends | 130 to 140 | 1 to red, 2 to black |
| [V05] ×1 | C05 relay coil and mains sense | 6-way, pins 1, 3, 5 used | two push-ons, one bare end | red 140 to 150, blue 170 to 180, white 160 to 165 | 1 to push-on "86", 3 to "85", 5 to the bare end "30" |
| [V06] ×1 | C06 inverter on/off | 2-way | small white 2-way plug | 170 to 180 | 1 to 1, 2 to 2 |
| [V07] ×1 | C07 button | 2-way | the lid button, already soldered on | 300 to 310 | 1 to 2: open, closed while pressed |
| [V08] ×1 | C08 LED board | 4-way | the same 4-way plug | 160 to 170 | 1 to 1, 2 to 2, 3 to 3, 4 to 4 |
| [V09] ×1 | C09 fan | none | fan 80 × 80 × 15 mm with a small white 3-way plug | 110 to 120 | red in pin 1, black in pin 2, pin 3 empty |
| [V16] ×1 | C16 inverter mains output | none | white 6-way plug; three tinned ends | L and N 280 to 290, earth 300 to 310 | 6 to black, 4 to white, 1 to green/yellow; 2, 3, 5 empty |

<!-- src: cable sheets C02, C04 to C09, C16, rev AH -->

The button [P14] ×1 comes on C07 and isn't a separate part. C01 is the lead you already have on the shunt.

1. Read the printed label on each cable and lay it on its row.
2. Measure the length from the front face of the plug to the centre of the ring, or to the tip.
3. **Find pin 1 on C02 and C04 to C08:** hold the plug with the wires toward you and the latch on top. Pin 1 is bottom right; the numbers run right to left, bottom row first. Go by position and colour, not by numbers moulded on the plug. C09 and C16 have another make of plug: this rule doesn't hold there. Go by the colours in the table, and by steps 6.21 and 6.22. <!-- src: pin-check-AH.md, When the vendor cables arrive -->
4. Meter on beep. Check each wire end to end, then each pin against all the others of the same plug: only the listed pairs may beep.
5. Pull each wire once at its plug, firmly, by hand. Nothing moves.

**Check:** eight cables, every pair beeps, no other does.
**If it's wrong:** a cable at the wrong length or pin goes back. Never move a pin yourself: the extraction tool and the spare terminals aren't here. On C02, red longer than 167 mm or orange longer than 155 mm isn't allowed. They sit behind the 250 A and the 50 A fuse, but those don't protect wire this thin (18 AWG): a short on it would burn the wire before the fuse blows. The small fuses that do protect it are on the board. <!-- src: pin-check-AH.md C02 row; sheet C02 lengths -->
**Stop if:** C16's black isn't on pin 6 and white on pin 4. It carries 120 V.

![Vendor cables laid out, with plug pin numbers](fig/vendor-cables.png)

### 4.15 Spares and one-shot parts
*5 min to read · live: nothing*

**Why:** some mistakes cost a screw, others two weeks. Know which before you make a try.

| Part | What a failed try uses up | Bought / fitted | Running out costs |
|---|---|---|---|
| [W9] Powerpole contact | one contact | 7 / 4, and one goes in the trial | after the second bad one: a DigiKey order |
| [W4] ring M8, yellow | one ring and about 10 mm of wire | 9, one left after the trials | a DigiKey order |
| [W6] yellow push-on | one | 8, three left after the trials | a DigiKey order |
| [W2] ring M4, red | one ring and about 10 mm of wire | 10 / 6, one goes in the trial, so three are left | a DigiKey order |
| [W20] ring for the minus rail | one | 3 / 1, one goes in the trial | a DigiKey order |
| [W11] C13 plug | clamp and jacket, if cut too short | 1 / 1 | a DigiKey order |
| [C1] solder sleeve | one | 10 / 2, one goes in the trial | – |
| [P11a] housing | its springs, if the contacts are pulled out | 1 / 1 | a DigiKey order |
| [P13b] outlet | its latches ⚠️ not known whether they survive | 1 / 1 | a DigiKey order |
| [NTC] thermistor | one | 15 / 5 on the pack's flex, 5 on the bench flex | – |
| [K1101] small relay | relay, maybe the board's pads | 3 / 1, one is for practice and one is spare | a DigiKey order |
| [H202], [H203], [H204], [H205] headers | one | no spare | a DigiKey order |
| [F201], [F202] glass fuses | one | 3 / 1 each | – |
| [P9a], [P9b], [P9c] block fuses | one | 1 / 1 each | about 2 days <!-- src: fuses.md, his decision 16 Dec --> |
| Series bars [X14], [X15] and − rail [X19] | the bar, if a thread tears or a tap breaks | no spare | a SendCutSend order: parts paid 24 Dec are due 5 Jan, so about 12 days |
| Body, lid, plates, decks | the part, if a pressed nut spins or a nylon thread hole tears | no spare | the same, about 12 days |
| [X13] cell film | one, if creased | 13 / 9 | – |
| Nylon screws [D2], [D3], [D7] | snap past the quarter turn | 11 / 9, 10 / 8, 10 / 7 | Bolt Depot or DigiKey order |
| Nylon posts [D1], [D4], [D6] | thread strips | one spare each | a DigiKey order |
| Lock nuts [M2] | nylon ring, after one removal | 10 / 8 | Bolt Depot order; M6 A2 lock nuts are also sold locally |
| Lock nuts [J16] | the same | 4 / 2 | the same, 1/4-20 stainless |
| Conical washers [S15], [S19], [J13], [J14] | once pressed flat | many | – |
| [S9] fan screws | cut their own thread; the hole takes them well only once | 25 / 4, but the **fan** is single | a new cable C09 |
| [P20], [P21] bumpers | the glue, once peeled off | 50 / 4 and 144 / 2 | – |
| Kapton, epoxy, Loctite | what you used | one roll, one tube, one bottle | any shop |
| Vendor cables | the cable | 1 / 1 each | the vendor's time, not known ⚠️ |
| Flex [FLEX] | the flex, if creased or a pad lifts | 5 / 2 | three tries |
| Control board [BMS] | the board | 5 / 1 | its small DigiKey parts have few spares, see above |
| LED board [LED] | the board | 2 with parts / 1 | one try |

<!-- src: bought / fitted from the parts list; what trials use: section 6; SendCutSend date: OUTLINE sitting D -->

⚠️ How many days a small second DigiKey, McMaster or Bolt Depot order takes isn't stated by any source here. Count on about a week.

1. Read the rows for the section you're about to start.
2. When the last spare is gone, order at once. Don't wait for the next mistake.

**Check:** you can name the three single parts of the section you start next.

### 4.16 Close the counting
*after the last parcel · 15 min · live: nothing*

1. Go through the bag list in 4.1. Every bag is filled and closed.
2. Write each missing or wrong part on the record sheet with the section it stops.
3. Order replacements in one go.

| Missing | You can still do | Stops |
|---|---|---|
| SendCutSend parts | sections 5 to 8 | 9 |
| Contactor, fuse blocks or SB175 | 5 to 7 | 9, power bay |
| Control board | 5, 6, 8, 9, 10 | 11 at the board's step |
| LED board | 5 to 10 | 11 from the diffuser on |
| Flex | 5, 6, 8, 9 | 10 |
| Vendor cables | 5, 6, 9, 10 | board tests in 7, fan and button in 8, then 11 |
| Rods | 5 to 9 | 10 |
| Fuses | up to 11 | 11 (50 A, 30 A), 12 (250 A) |

**Check:** no open line on the record sheet stops the section you want to do next.
