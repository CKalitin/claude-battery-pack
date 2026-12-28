# Part 1b: does the order work? Five points (24 Dec 2026, Vancouver)

**Yes, with two small cut changes and two guide pins. The 27 kg drop fails and stays out.**
All from the current STLs, nominal geometry, by my own scripts; not an assembly run. "Room" is the free gap beside the part named.

| Point | Verdict | Number that decides |
|---|---|---|
| 1 Sockets with deck 2 on | PASS | least room beside a socket 2.9 mm |
| 2 5191 down after deck 2 | PASS | least room 2.5 mm |
| 3 Float at node A | PASS with the two cuts | play 1.65 mm in y, narrowest gap 1.5 mm; need 0.9 mm |
| 4 Drop | stack PASS; unit PASS with guide pins; 27 kg FAIL | unit window 1.0 mm; 27 kg touches live at 1.5° |
| 5 Deck-1 screws from the side | PASS with the key cut to 36 mm; torque by hand | key needs 15.7 mm of 22.8 mm; least stroke 95° |

## Cut changes: two, decided by main-battery on 24 Dec
Aim: 1.5 mm each way sideways; the need is 0.9 mm. Both are in the model, the flats and the cart. Checked on 24 Dec 2026 with both cuts in: full CAD check CLEAN, evening order PASS in every stage, also with the unit 1.5 mm off to each side. A 10.0 mm slot was tried first and rejected: it let the shunt come within 2.89 mm of the side wall in the worst case (floor 3.0); 9.8 leaves 3.02.

| Part | Feature | Before | Now | Gives |
|---|---|---|---|---|
| bus_pack_neg | node-A hole at (−134, −59) | Ø8.6 | **slot 8.6 × 9.8, long way in y** | play in y 1.05 to 1.65 mm |
| deck1 | window for the + flange, inner edge | y 10.0 | **y 11.0** | room to the M10 head 1.1 to 2.1 mm |

The slot leaves 183 mm² under the bolt's 17.9 mm flange (194 before), about 28 MPa at 8 N·m (K 0.2 assumed).

**Proposed and not taken:** a slot in strap_main's foot, a wider − riser window in deck 1, a shorter bus_pack_pos flange. Those three gaps stay 1.5 mm, which is enough, and the 5191 keeps its whole seat.

## 1. Sockets with deck 2, inverter, board and leads on: PASS
| Nut | Socket Ø | Nearest part, from the axis | Room | When |
|---|---|---|---|---|
| Node A M8 | 18 | shunt board 14.2 mm; wall 22.8; fan 25.3 (riding on deck 2) | 5.2 mm | evening |
| 5191 M10 | 23.5 | deck 2 and board 14.6 mm; J5 header 14.7; contactor 15.5 | 2.9 mm | evening |
| 2151, 30 A stud | 18 | C02 black wire 14.0 mm | 5.0 mm | bench |
| 2151, 50 A stud | 18 | C13 lead 17.7 mm | 8.7 mm | bench |
| Node B M8 | 18 | C12 10.0 mm | 1.0 mm to a lead that can be pressed aside; shunt board 5.2 mm | bench, before C01 and C02 are laid over it |
| 2151 M10 | 23.5 | its own strap 18.8 mm | 7.1 mm | bay build, before the SB175 |
| SB175, two nuts | – | they face down (z 239.0 to 246.6), 17 mm above deck 1 | not reachable once deck 1 is on | bay build, plate upside down, both tightenings there |

**Hand room:** above the walls (z 324) and the board's plugs (z 337) there is nothing overhead. At node A and the M10 the wrench needs about 75 mm of extension above the nut. The 5191 needs the M10 socket no thicker than 23.5 mm down to the nut.

## 2. 5191 straight down after deck 2: PASS
Least sideways room over the whole way down: G10 key 2.5 mm (by design), contactor 3.5 mm, deck 2, board and J5 header 4.8 mm, board posts 5.2 mm. No lead comes within 12 mm in its modelled route. J5 stays unplugged and loose leads stay tied back until it's down.

## 3. Float at node A: PASS with the two cuts
**Leave the bay screws tight.** Loosening them gains only 0.2 mm, and with deck 2 on they aren't reachable: leads lie right over four of the five, and the fifth, (86, −25), has only 3.0 mm from its axis to a lead and 3.5 mm to deck 2. Their play isn't needed with the slot.

| Play in y, bay tight | Round hole | With the slot |
|---|---|---|
| Bar on the cell studs (6.6 on M6) | 0.30 | 0.30 |
| Deck 1 on its front screws (4.3 on M4) | 0.15 | 0.15 |
| Bolt in the bar's flange | 0.30 | 1.00 |
| Bolt in the shunt (never modified) | 0.30 | 0.30 |
| **Sum, each way** | **1.05 mm** | **1.65 mm** |

- Against the need: the copper audit in `docs/structure.md` puts the sideways error at ±0.8 to 0.9 mm (RSS). The round hole's 1.05 mm barely covered that; the slot gives 1.65 mm, and the parts around it leave 1.5 mm.
- **In x** the bars slide 2.8 mm each way on their slots, plus the same bolt play. The limit is the rear edge of deck 1's window: only 0.6 mm to the − flange, and its web allows no wider cut. So the rehearsal sets x: pack bars loose, unit down, bars move to fit, lines marked on the bars. In the evening they go back to the lines within 0.5 mm.
- **M10:** nothing of the unit engages it. The block comes later and floats. What counts is the room round its head: 1.1 mm in x to the bay plate (it's the bar's end stop, set by the same lines) and 2.1 mm in y with the wider window.
- **Deck-1 screws:** front holes ±0.15 mm. The rear slots are 10 mm long in x and ±0.2 mm in y, plus about 0.9 mm from turning the deck in its front holes. That covers ±0.9 mm, **the need with nothing to spare**. The rehearsal checks it with the real stack; if a rear screw won't start, the clamp is loosened and the end plate moved while everything is still single cells.
- **Height:** the same audit gives ±1.4 mm RSS at node A. Sideways play doesn't cure that. The shims on the deck-1 standoffs set it: chosen in the dry fit (10.6), checked in the rehearsal. No M8 shims.

## 4. The drops
Offset or tilt at first touch, model to about 0.5 mm. Heights are above the home position. Tilt steps were coarse (0.1 to 0.5° up to 2°, then 1° and 2° steps).

| Drop | First rigid touch | First live copper to metal |
|---|---|---|
| **Stack, 22 kg, no bars** | sideways 2.5 mm at 200 mm; rearward 2.0 mm at 120 mm (earth-ring sleeve on the wall). Tilt 1.0° end to end, 1.5° side to side | none up to 10 mm; cell edge at 6° |
| **Unit, 4.6 kg, onto live bars** | free above 60 mm. 1.5 mm at 60 mm (charger to a wall earth nut). **1.0 mm forward at 30 mm** (deck 1 to the − riser). Tilt 2° at 30 mm | none up to 10 mm or 6° down to 30 mm height; 10 mm or 6° at 10 mm height; **3° at 3 mm height** (contactor to the + flange) |
| **Old 27 kg drop** | 1.5 mm sideways and 0.4° at 60 mm | **1.5° at 60 mm** (shunt board to the wall); 3° at 120 mm (pack − bar) |

The unit's first touches are G10 on copper, which isn't a short. The shunt over bolt A is meant to touch and makes the shunt pack −.

**What people hold** (my estimate, no source): 22 to 27 kg on straps ±5 mm and ±2°; the 4.6 kg unit ±3 mm and ±2°.
- **Stack: PASS without a guide.** It will rub: the walls guide it, and nothing joined is live. Line the walls with card and cover the earth-ring sleeves; that is what gets hurt.
- **Unit: guide needed.** Two M4 threaded rods, about 100 mm, hand-tight in the two deck-1 standoffs on the converter side, (−149.1, 48) and (151.9, 55). Deck 1's own holes run down them from about 75 mm up, so the play is 0.15 to 0.2 mm before anything can touch. Make the rear one 15 mm longer, so you find one hole at a time. Room round the pins: 2.0 mm to deck 2 at the rear, over 20 mm at the front. Bought rod, no cut part, a few dollars [my estimate], in no order. They go in during prep, before the cells are joined, and come out upwards after the landing. The rear one is 6 mm clear of the fan in its final place.
- **27 kg: FAIL.** The hold is worse than the tilt that puts pack − on the wall.

## 5. The four deck-1 screws: PASS with a cut key, torque by hand
**Corrected 25 Dec.** The fan now goes down in its final place behind deck 2. My first version had it lying on top and said the key needs no cutting. That's no longer true: uncut, the key turns only 30° and 35° at the two rear screws, and a hex key needs 60° to be re-set.

**Tool:** [Bondhus 12254](https://bondhustools.com/Item/bondhus_12254), 2.5 mm hex L-key, USD 3.80. Short arm 17 mm ⚠️ (read from the maker's table, whose column names were images; measure it), stays uncut. Long arm 54 mm, **cut to 36 mm**.

| Screw | Longest stroke, uncut 54 mm | Longest stroke, cut to 36 mm |
|---|---|---|
| Rear, strip side (−149.1, −55) | 30° | **95°** |
| Rear, converter side (−149.1, 48) | 35° | **155°** |
| Front, strip side (151.9, −48) | 170° | 255° |
| Front, converter side (151.9, 55) | 205° | 285° |

- **Height:** 17 mm less 1.3 mm in the socket is 15.7 mm over the seated head, against 22.8 mm at (151.9, −48). While the screw still stands about 6 mm up, 16.8 mm is left: only 1 mm spare, so start it with the fingers.
- **Torque:** not measured at three of the four. 1.2 N·m on this key is 40 N at 30 mm, and the scale has no room in the gap. Tight by hand, then a paper strip under each corner of deck 1. The front converter-side screw is open from above (23.5 mm) and takes the MP014811 driver. The value 1.2 N·m is our own.
- **No torque tool with a published fit found.** The [Check-Line DTF-50](https://www.checkline.com/product/DTF) (0.3 to 6 N·m, head 11.4 mm, USD 395) doesn't state its height with a bit. I wouldn't buy it.

## Not proven
- Real parts, tolerance of the bought parts, flexible leads and the ribbons. The rehearsal in prep is the test for all of them.
- The sweeps above are straight and sampled. Your assembly run is the check that counts.

Scripts: `p123.py`, `float.py`, `tilt.py` (stack, unit, whole), `key_fan.py` (point 5, fan in its final place), `ribbon.py`. Step order: `order.md`, updated for tight bay screws and the guide pins.
