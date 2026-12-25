## 11. Assembly: from the module in the shell to the last signal plug

At the end of this section the pack is built up to its signal cables: module, decks, power bay, inverter, board, fan, all power leads and plugs J2 to J7. The main fuse, the Z-strap, J1, J8 and the lid are still out (section 12), so nothing can switch on. Before you start, sections 5 to 10 must be finished, including every 24 h wait on the module and the power bay: their nuts can't be reached any more after step 11.4. <!-- src: README v17 steps 1 to 14; docs/torque.md line 42 --> Allow about 8.5 hours, best in three sittings. Safe places to stop are the ends of steps 11.6, 11.10 and 11.15, with a dry sheet of cardboard over the open top and a note on it: "Live inside, no fuse".

### How to read positions in this section

- **Front** is the end with the front plate and the LED board. **Rear** is the end with the fan.
- **Strip side** is the long wall beside the copper strip (shunt, grey SB175, fuse block, contactor). It is on your left when you face the front plate from outside.
- **Converter side** is the other long wall, beside the charger and the inverter. In section 10 the strip side was the near side and the converter side the far side.
- **Clock directions** are for the way a ring's sleeve points. Look down from above with the front plate at 12 o'clock. The strip side is then 3 o'clock, the rear 6 o'clock, the converter side 9 o'clock.
- Distances are from the inside face of a plate or wall. "Below the wall top" means below the upper edge of the red side walls. The plates stand higher than the walls. <!-- src: model: front plate inner face x 175.5, rear -165.8, walls y ±85.4, wall top z 317.8; all distances below are computed from these --> All positions come from the design model; nothing has been built yet ⚠️. A few millimetres either way are fine unless a clearance is given.

![Top view with sides, clock directions and the main parts named](fig/11_map.png)

### What is live, and what covers it

The cells can't be switched off. About 13 V stands between pack + and pack − with no fuse, and a tool across them would carry about 16 kA (estimate). <!-- src: README v17 "Before you touch the cells" --> It won't shock you through dry skin; it burns, and it throws molten metal.

| From step | Joins pack + | Joins pack − | Cover |
|---|---|---|---|
| 11.1 | + pack bar, its raised end and M10 bolt | − pack bar, its raised end and M8 bolt | Kapton cap on each bolt and raised end; Mylar over the module |
| 11.1 | series bars and cell nuts, at 3 to 10 V in between | the same | Mylar over the module, then deck 1 |
| 11.1 | flex tail fingers (up to 13 V) | flex tail fingers | Kapton round the end, both faces, until section 12 |
| 11.7 | nothing new | shunt, − rail, SB175 contact marked −, node B | cardboard over the strip when you are not working on it |
| 11.10 | main fuse block: M10 nut, base, fuse seat | nothing new | one strip of Kapton over seat and nut, until section 12 |
| 11.16 | nothing new | inverter − and its case-side electronics | none needed |
| 11.17 | nothing new | charger − | none needed |
| 11.20 | nothing new | board ground, and the metal of the antenna jack | Kapton all round the jack |

Dead until section 12: the main fuse block's top stud, the contactor, the + rail, the SB175 contact marked +, the double fuse block and the B+ ring. The inverter side can still hold charge in its capacitors after a bench test, so step 11.11 measures it. <!-- src: README v17 steps 8, 15 and "Fuses and live parts" -->

**Every time you work in the pack:** rings, watch and bracelets off; safety glasses on; tape the shaft of every tool so only the tip is bare; one bare place open at a time; no tool ever laid on the pack. <!-- src: README v17 "Before you touch the cells" -->

### 11.1 Gate: shell and stand ready for the module
*README 0, 0b, 1 · 20 min · live: nothing at the shell; the module, still covered on its own bench, has about 13 V from + pack bar to − pack bar*

**Why:** the module doesn't come out easily. After this step it weighs down on the shell floor, and the wall earth joints and the side pads are out of reach of any torque tool.

**Have ready**
- Shell on its two blocks, both plates parked (from section 9)
- Module, covered, with step 10.10 ticked, readings included (from section 10)

**Tools:** torch, mirror, steel rule, tape. Use the steel rule at the empty shell only, then put it away.

1. Go round the shell and fill in the table. The module stays covered until the last line is ticked.

| Check | How | Limit | Result |
|---|---|---|---|
| Module | step 10.10, last readings | ticked today; about 12.9 V | reading ____ |
| Shell floor | torch, look and wipe | empty: no screw, chip or swarf | reading ____ |
| Body halves | look along the floor joint | butted together, no step | reading ____ |
| Blocks | look from below | two, across the shell; all four floor holes free, about 36 mm of air under them | reading ____ |
| Front plate parked | the two bottom screws only | one spacer and one washer on each, no more: the short earth lead has 0.2 mm to spare | reading ____ |
| Rear plate parked | the two bottom screws only | one spacer and one washer on each; no screw in the upper holes | reading ____ |
| Gap at both plates | rule, plate to body tab | 32 to 33 mm, the same left and right | reading ____ |
| Side pads | two inside each wall, 24 mm from the front and 14 mm from the rear plate's home position, half-way up | four, stuck, tapered face inward | reading ____ |
| Wall earth sleeves | three, near the wall top | pointing down at 45° or a little steeper; the front one toward the front, the rear two toward the rear | reading ____ |
| Earth joints | bench bond test of section 9 | passed and written down | reading ____ |
| Short front earth lead | from the converter-side wall to the front plate | flat along the wall, nothing in the opening | reading ____ |
| Two rear earth leads | from the walls to the rear plate | behind the opening, nothing hanging in | reading ____ |
| Long earth lead | on the front plate | coiled and taped to the plate | reading ____ |
| Thin green/yellow lead C03 | from the rear plate | hung out over the plate's top, away from the opening | reading ____ |
| Film strip | inner face of the rear plate, converter side of the middle | stuck flat | reading ____ |
| For the floor | four M4 x 20 screws, Loctite 243, 2.5 mm L-key | lying beside the shell | reading ____ |
| For the lift | second person and two straps | both there | reading ____ |

<!-- src: README build stand, 0, 0b (parking 32.55 = 31.75 spacer + 0.8 washer; 0.2 mm spare; 35.8 mm under heads; pads x ±151.9, z 188; sleeves 45 deg); pads from plate: 175.5-151.9=23.6, 165.8-151.9=13.9; voltage step 10.10 -->

Any box outside its limit: stop, and put it right while the shell is empty.

**Check:** seventeen boxes filled in, all inside their limits. The 32 to 33 mm is the design's 32.55 mm with my own reading allowance.
**If it's wrong:** An earth sleeve stands too flat: loosen its screw, turn the sleeve, tighten again to **0.4 N·m** with the torque screwdriver. <!-- src: README step 0 --> A plate stands further out on one side: a second washer, or a spacer not square. A bond test is missing: do it now, because a spun nut is cheap to fix here.

![Empty shell from above with everything parked: plates, sleeves, pads, leads](fig/11_gate.png)

### 11.2 Lower the module into the shell
*README 1 · 40 min · live: + pack bar and raised end against − pack bar and raised end, about 13 V, no fuse*

**Second person:** carries one end for the whole lift. The module is about 22 kg, live, and must come down level. Don't start alone. <!-- src: README v17 step 1 -->

**Why:** it goes straight down between the two parked plates because a tilted module would hit the front earth sleeve. The model leaves 0.67 mm there. <!-- src: assembly-check.txt line 18 -->

**Have ready**
- [M3] ×4 Button head M4 x 20 (Bolt Depot 6626)
- Threadlocker, Loctite 243
- Two lifting straps, each rated for the whole module ⚠️ not in any order

**Tools:** 2.5 mm hex L-key, torch

1. Cover the whole module top with the two clear covers from section 10 (called the Mylar from here on) and tape them down. The raised bar ends stay under it.
2. Turn the module the right way round: the end with the flex tail goes to the rear. The − raised end is then at the rear on the strip side, the + raised end at the front. If they are the other way, set the module down again and turn it: the flex couldn't reach the board.
3. Stand the flex tail straight up and tape it to itself so it can't swing. Don't crease it.
4. Lay the thin green/yellow lead of the rear plate (cable C03) out over the top of the rear plate, away from the opening.
5. Pass one strap under each end plate. Never lift by the bars or the rods.
6. One person at each end. Lift, and stop with the module above the opening.
7. Move it toward the strip side until it is as close to that wall as the side pads allow. This gives the front earth sleeve on the converter side its room.
8. Lower it slowly and level, about 360 mm in all. Don't touch the parked plates: each hangs on two screws. <!-- src: assembly-check.txt sweep 360 mm; README build stand -->
9. Watch the earth sleeve near the front corner on the converter side all the way down.
10. When the module stands on the floor, slide the straps out toward the ends.
11. From below, look through the four screw holes in the shell floor, two near each end. Nudge the module until you see a nut in each hole. <!-- src: hold-downs x ±155.7, y ±47 -->
12. Put one drop of Loctite 243 on the first screw. Push it up from below and turn it in by hand, four turns.
13. Do the same with the other three, then tighten all four with the short leg of the L-key, **hand-tight**. No torque tool fits in the 35.8 mm under the heads. <!-- src: docs/torque.md line 25; README step 1 -->

**Check:** all four heads flat against the floor. The module doesn't move when you push it sideways. Flex tail at the rear. Meter from + bar to a bare shell thread, then − bar to the same thread: no steady voltage.
**If it's wrong:** A screw won't start: loosen the others and shift the module, don't force it. The module sticks on the way down: lift it out again, look at the earth sleeve and turn it back to 45° or steeper. A nut spins: its end plate pocket is damaged, and the module has to come out. The order has 2 spare screws. The way back is four screws out, then a straight lift by two people.
**Stop if:** the module was dropped, even a little. It is out of service until every cell and joint is checked. <!-- src: README "A dropped pack is out of service" -->

![Module going down between the parked plates, close to the strip side](fig/11_lower_module.png)

### 11.3 Rear plate home
*README 1b · 20 min · live: + and − pack bars, about 13 V, no fuse; the module stays covered*

**Why:** the plate comes after the module because its earth screws would stand in the way of the module's floor sheet. <!-- src: README "Why the rear plate goes on after the module" -->

**Have ready**
- [S1] ×7 Button head M4 x 6 (Bolt Depot 6620)
- [D5] ×7 Flat washer M4 (Bolt Depot 4514)
- Rear plate, parked, with its earth joints and film strip (from section 9)

**Tools:** torque screwdriver 0.1 to 1.2 N·m, 2.5 mm bit, 2.5 mm L-key, tape

1. Look at the inside of the rear plate. The strip of film must lie there, on the converter side of the middle, where the flex tail will run.
2. Hold the plate with one hand. Take out the two parking screws at the bottom, then their washers and spacers.
3. Hold the flex tail up and forward, clear of the plate's edge.
4. Slide the plate 32.55 mm toward the module until it meets the body tabs. Keep it upright; no lead may get caught.
5. Put a washer on each M4 x 6 screw. Start all seven from outside by hand: two at the bottom corners, one at the bottom middle, two half-way up, two at the top.
6. Tighten in a cross pattern to **1.0 N·m**. ⚠️ This is our own value; there is no maker's figure. <!-- src: docs/torque.md line 31 -->
7. Fold the two thick green/yellow earth leads up into the two rear corners and tape them to the plate.
8. Tape the thin green/yellow lead (C03) upright on the plate, 28 mm from the strip-side wall. <!-- src: README 1b y -57 -->
9. Straighten the flex tail and tape it upright, flat on the film strip. Its tip ends just below the top edge of the plate. It stays there until step 11.15. <!-- src: README step 2: z 384 against 391 -->

**Check:** no gap between plate and tabs at all seven screws. Seen from above, nothing sticks out into the opening except tape-flat leads. The film lies between the flex and the plate everywhere.
**If it's wrong:** A screw binds in its thread: powder coat. Take it out and chase the tab with the M4 tap, with the module covered and a magnet or tape under the hole for the chips. The way back is seven screws out and the plate straight back.

![Rear corner from above: flex tail, two earth loops and C03 taped flat](fig/11_rear_plate.png)

### 11.4 Deck 1 with the charger
*README 2 · 35 min · live: every bar on the module while the Mylar is off, then the + and − raised ends in the deck window, about 13 V, no fuse*

**Second person:** useful, because one can guide the leads while the other lowers.

**Why:** everything at the rear is parked before the deck comes down, because the charger's terminals and plug can't be reached afterwards.

**Have ready**
- [M7] ×4 Button head M4 x 12 (Bolt Depot 6624)
- [C5] ×2 Cable tie 100 mm (DigiKey)
- Deck 1 with charger, C15 with the inlet on its other end, C10 (carrying C05), C12, five short and four long nylon posts (from section 9)
- Kapton tape for the wall's top edge
- The shim count found in the dry fit (from section 10)

**Tools:** multimeter, torque screwdriver, 2.5 mm bit, tape, Mylar sheet

1. On the bench, last look at the charger, because nothing reaches it later: rocker on **I** and taped, setting written down as 14.2 V, red lock of the plug slid home. Red C10 is in the screw marked V+, black C12 in V−; swapped, the charger dies. Prove it on ohms: C10's push-on to the V+ screw under 1 Ω, C12's ring to the V− screw under 1 Ω: readings ____ and ____. Pull both lightly. <!-- src: README 0a and 2 -->
2. Tape C10 with its yellow push-on, and all of C05 hanging on it, in a loose bundle standing up at the rear corner on the converter side. That is under the cut-away corner of deck 2.
3. Tape C12's ring end up at the rear, on the strip side of the charger. Wrap the ring in Kapton.
4. Free C15's coil from the deck. The inlet stays on it, its pins and both earth rings taped. Hold inlet and coil above the charger while the deck goes down.
5. Check that the shims lie under the four steel standoffs on the module, the same number under each.
6. Take off the big Mylar sheet. Leave the Kapton caps on both raised ends and bolts.
7. Press the earth lead near the front corner on the converter side flat against the wall.
8. Right way round: charger on the converter side, C15's plug toward the front, the charger's two thick leads toward the rear. Hold deck 1 level. Lower it straight down over the two raised ends.
9. The flex lies flat in an S on the bars. Deck 1 comes to rest above it. Look from the rear that it isn't pinched.
10. Deck 1 must sit on all four standoffs without being pushed. Start four M4 x 12, one in each corner, and tighten to **1.2 N·m**. With the 22 mm aluminium standoffs use **1.0 N·m**. <!-- src: README step 2; docs/hardware-bom.md M5b -->
11. Lay the Mylar over the deck window at once. The two raised ends stand in it, bare copper under their caps.
12. Put Kapton over the top edge of the converter-side wall, 40 to 60 mm behind the front plate's place. Lead C15 forward beside the front long post, on the wall side of it, its three wires one above the other. Bend no tighter than 8 mm. <!-- src: README step 2 --> 
13. Tie the three wires together in two places, to each other only: the first tie about 30 mm past the long post, the second about 32 mm further on. Turn the heads up and cut them flush. When the lid goes on (12.25) they should end up here: the first 36 mm from the front plate, 15 mm from the converter-side wall and 61 mm below the wall top; the second 33 mm, 31 mm and 33 mm. <!-- src: cad/harness17_ties.json w_a1_ac_in (139.2,70.8,257.0); second tie (142.3,54.3,284.5): earlier model, still on the lead's path -->
14. Take the three wires straight up beside the wall, 44 to 52 mm behind the front plate's place and 5 to 12 mm from the wall, then over the wall's top edge on the Kapton. **Not further back:** deck 2 comes down 2.8 mm past the wall's top lip there, and one wire is 2.9 mm thick. Don't push the earth ring on the wall round. <!-- src: README step 2: x 123 to 131, y 73 to 80, deck 2 front edge x 121; plate face x 175.5, wall y 85.4 -->
15. Tape the wires to the outside of the wall. About 200 mm hangs outside with the inlet on it, clear of the bench. The inlet stays there until 12.13. **No cord goes into it.**

**Check:** a paper strip can't be pushed under any corner of deck 1. The flex slides a little when touched. Meter from the + raised end cap (lift one corner of the tape) to any of the four screws: no steady voltage. Close the tape again.
**If it's wrong:** One corner is high: the shims differ, or the flex or a lead is under the deck. Four screws out, lift straight up, look. Bars pushed up or down: go back to the shim count of the dry fit.

![Deck 1 coming down: where C10 with C05, C12 and C15 are parked](fig/11_deck1.png)

### 11.5 LED board and diffuser
*README 3 · 25 min · live: under covers only: + and − raised ends, about 13 V*

**Why:** the board needs the 32 mm gap in front of it, so it goes in before the front plate slides home.

**Have ready**
- [X22] ×1 Diffuser, white acrylic (SendCutSend)
- [LED] ×1 Front LED board, tested (from section 7)
- [S8] ×4 Round spacer 3 mm, nylon (DigiKey)
- [S6] ×4 Button head M3 x 12 (Bolt Depot 7221)

**Tools:** 2 mm hex L-key, tape

1. If the spacers aren't on the board yet, stick one over each of its four mounting holes, on the LED side. A loose spacer would fall into the pack. <!-- src: assembly-check.txt step 3 -->
2. Right way round: LEDs toward the front plate, the 4-pin header on the back, at the top, on the strip side. Its opening looks up. <!-- src: model ledboard_hdr x 152-166, y -78..-68, z 291-304 -->
3. Press the front earth lead on the converter side flat against the wall and hold it with tape. The diffuser passes 0.7 mm from it. <!-- src: README step 3: lead y 82.5-85.4, diffuser 81.8 -->
4. Lower the board in front of the module, its back to the four brass standoffs.
5. Lower the diffuser in front of the board, between the board and the parked plate. Take its protective film off first.
6. Put the short leg of the L-key through the 32 mm gap. Run the four screws through diffuser, spacer and board into the standoffs. <!-- src: README step 3 -->
7. Finger tight, then a quarter turn. The acrylic cracks if you go on.

**Check:** the diffuser doesn't rattle. The header points up and is clean inside. The earth lead isn't trapped behind the diffuser.
**If it's wrong:** A screw won't reach its thread: a spacer has slipped. Take the diffuser up again. The orders hold 2 spare spacers and 2 spare screws, but only one diffuser.

![LED board and diffuser in the gap behind the parked front plate](fig/11_led.png)

### 11.6 Front plate home, feet on, blocks out
*README 4 · 35 min · live: under covers only: + and − raised ends, about 13 V*

**Second person:** holds the pack while you slide each block out. One end weighs about 12 kg (estimate ⚠️). <!-- src: README "What holds it" -->

**Why:** the earth lead is shaped by hand because, left alone, it would stand up into the lid's path.

**Have ready**
- [S1] ×7 Button head M4 x 6 (Bolt Depot 6620)
- [D5] ×7 Flat washer M4 (Bolt Depot 4514)
- [P22] ×1 Rubber edge trim, cut into 4 pieces of 12 mm (McMaster 8507K43)
- Front plate, parked, with its earth stud done and the long earth lead coiled and taped to it, its loose ring in Kapton (from section 9)

**Tools:** torque screwdriver, 2.5 mm bit, an 18 mm round rod or socket as a bending form

1. Hold the plate. Take out the two parking screws, washers and spacers.
2. Free the short earth lead from the wall. Slide the plate 32.55 mm toward the module.
3. Fit seven screws with washers, in the same places as on the rear plate. Cross pattern, **1.0 N·m** ⚠️. <!-- src: docs/torque.md line 31 -->
4. Shape the short earth lead between wall and front stud. It leaves the ring straight for 3 mm, curves toward the middle of the pack to 35 mm from the wall, dips to 34 mm below the wall top, and comes back along the wall to its screw. <!-- src: README step 4: y 50, lowest z 284 -->
5. Keep every bend at 9 mm radius or more, formed over the 18 mm rod. Never bend at the mouth of a sleeve. <!-- src: README step 4 -->
6. Push one piece of rubber trim up onto each of the four legs. It goes on now because it would block the plate earlier.
7. One person lifts the front end a little, the other slides the front block out. Then the rear.

**Check:** the pack stands on four rubber feet and doesn't rock. The short earth lead points inward and down and touches neither the wall top nor the LED board. Tug it: neither ring turns.
**If it's wrong:** The plate stands off at one corner: a lead is behind it. An earth ring has turned: the plate must come off again, because no torque tool fits its nut with the plate on. <!-- src: README step 0 -->

![Front corner on the converter side: shape of the short earth lead](fig/11_front_earth.png)

You can stop here. Mylar on, cardboard over the top.

### 11.7 Lower the power bay
*README 5 · 25 min · live: + raised end (under its cap) against − raised end and M8 bolt; from the moment the shunt touches the − raised end, the shunt, − rail and SB175 contact marked − are pack −*

**Why:** the − raised end has to be open here, so the + raised end must stay covered. A bay edge or a screw across the two would be an unfused short.

**Have ready**
- [D3] ×5 Nylon pan head M4 x 10 (Bolt Depot 21903)
- Power bay with shunt, SB175, double fuse block and contactor, after its second tightening (from section 9)

**Tools:** Phillips no. 2 screwdriver with taped shaft

1. Check on the bench: stripes unbroken on both contactor nuts, Kapton on the contactor's A1 nut, SB175 marked + and −.
2. Tape the shunt cable C01 up in a loop. It is soldered to the shunt and rides with it. Tape the contactor's cable C04 on top of the contactor.
3. Fold the Mylar back from the strip side only. The + raised end near the front keeps its Kapton cap and a second layer of Mylar.
4. Take the cap off the − raised end and its M8 bolt, near the rear on the strip side.
5. Hold C03 and the rear earth lead against the rear plate.
6. Right way round: contactor to the front, shunt to the rear, copper up. Hold the bay level. Lower it so that the free hole in the shunt goes over the M8 bolt.
7. The bay comes to rest on five short nylon posts. Start five nylon screws from above, then finger tight plus a quarter turn. <!-- src: docs/torque.md line 28 -->
8. Look at the front corner on the strip side: the LED header must stand free in the notch.
9. Lay cardboard over the copper strip.

**Check:** meter black on the − pack bar raised end, red on the SB175 contact marked −: 0.0 V. Red on the contact marked +: no steady voltage. The raised end of the − bar lies under the shunt, flat, with no gap.
**If it's wrong:** The shunt stands off the raised end: don't pull it down with the nut. The deck is too high: bay and deck 1 up again, and take the same shim out from under all four standoffs. A nylon screw snaps: turn the stub out with a small flat screwdriver. There are 2 spares for this and step 11.11 together.
**Stop if:** you see a spark. Lift the bay straight up and find what touched.

![Power bay going down: − bolt open, + raised end covered](fig/11_bay.png)

### 11.8 Two fuses on the double fuse block
*README 6 · 5 min · live: strip beside you at pack −; the fuse block itself is dead*

**Why:** each fuse sits beside its own load's stud, so that either one lifts out with only its own leads off.

**Have ready**
- [P9b] ×1 Inverter fuse, 50 A, Blue Sea 5177 (Fisheries Supply)
- [P9c] ×1 Charger fuse, 30 A, Blue Sea 5175 (Fisheries Supply)

**Tools:** none

1. Take the supplied nuts off both studs and keep them.
2. Put the **50 A** fuse on the stud next to the grey SB175. That is the inner stud, for the inverter. <!-- src: README step 6 -->
3. Put the **30 A** fuse on the stud next to the contactor. That is the outer stud, for the charger.
4. Turn each supplied nut on by two turns, only so that nothing gets lost.

**Check:** read the numbers aloud: 50 beside the grey block, 30 beside the black can. Swapped fuses would leave the charger lead behind 50 A and blow the 30 A one under inverter load.
**If it's wrong:** swap them now; later each needs its leads off first.

![Double fuse block: 50 A beside the SB175, 30 A beside the contactor](fig/11_fuses.png)

### 11.9 Main − joint and the board's ground ring
*README 7 · 15 min · live: this joint is pack −; pack + is the covered raised end at the front*

**Why:** all pack current returns through this joint, and the board takes its zero from it.

**Have ready**
- [J10] ×1 Flat washer M8 (Bolt Depot 4518)
- [J6] ×1 Nut M8 (Bolt Depot 4778)
- [V02] ×1 Cable C02, board power (cable vendor)

**Tools:** torque wrench, 13 mm deep socket no more than 18 mm outside, taped extension, paint pen

1. Wrap C02's red B+ ring in Kapton on its own, its bare barrel too, up to 5 mm onto the red insulation. It stays wrapped until section 12.
2. Find the bolt through the shunt: 32 mm from the rear plate, 26 mm from the strip-side wall.
3. Put C02's **black** ring on it, sleeve at 9 o'clock, toward the converter side.
4. Then the flat washer, then the nut by hand. Hold the sleeve at 9 o'clock.
5. Tighten to **8 N·m** ⚠️ (our calculation; the shunt has no published limit), then paint a stripe over nut and bolt. <!-- src: docs/torque.md line 16 -->
6. Tape the rest of C02 along the outside of the strip-side wall. Its plug points forward.

**Check:** the ring can't be turned by finger. Meter on millivolts, one probe on the bolt tip, one on the shunt copper beside the nut: 0 mV.
Only this one thin black ring is on the bolt.
**Never here:** C12 or C14. Their current would go round the shunt, and the board could neither see it nor trip on it. <!-- src: pin-check-AH section 4 -->
**If it's wrong:** The bolt turns with the nut: its serrated head has lost its grip. Hold the thread end with pliers and start again. <!-- src: README "Joint bolts" --> If it still turns, the bay and deck 1 must come off.

### 11.10 Main fuse block, without its fuse
*README 8 · 20 min · live: the block's base, M10 nut and fuse seat become pack + and have no fuse; the strip beside them is pack −*

**Why:** the 250 A fuse stays out until section 12. Without it the block's top stud is dead while you work above it. <!-- src: README step 8 -->

**Have ready**
- [P7] ×1 Main fuse block, Blue Sea 5191 (Defender)
- [J7] ×1 Nut M10, 8 mm high (Bolt Depot 4779)
- [X23] ×1 G10 key: a small wall, 52 mm long, high at one end, with a tab under it

**Tools:** torque wrench, 17 mm deep socket, taped to the tip; multimeter; Kapton

1. Cover the whole copper strip and the contactor with cardboard. From here you work on bare pack +.
2. Fold the Mylar back at the front and take the cap off the + raised end and its M10 bolt. They are 52 mm from the front plate, in the middle of the pack.
3. Right way round: the block's small M8 stud points up and lies on the converter side of the M10 bolt.
4. Drop the G10 key into the slot in front of the bolt, high end toward the converter side, until it stands on the bay plate. It limits how far the block can turn and stands between it and the in-bar. Nothing holds it down until the main fuse is in, so check that it still stands on the plate before you fit the Z-strap. **No key, no block:** turned far enough, the block's foot touches the in-bar and goes round the main fuse. <!-- src: bay17.g10_key; docs/reviews/worst-gaps-2026-12-24.md: up to 7.9 degrees of turn with the key, worst gap 2.88 with it and 0.55 without while the strap is off -->
5. Lower the block over the bolt, beside the key. The raised end of the + bar lies under the block's fuse strap, flat, with no gap. Turn the nut on by hand.
6. Tighten to **8.1 N·m** (72 in-lb) ⚠️, never above 8.47 N·m. The block may turn a little until it leans on the key. The wrench is ±4 %, so 8.1 can't pass the maximum. That maximum is Blue Sea's only published figure, and it is given for the small studs. Paint a stripe. <!-- src: docs/torque.md row 5191 / 2151 mounting; README step 8 -->
7. Take the wrench away before you do anything else. Look down: the key stands upright between the block and the in-bar over the block's whole length, and there are **at least 5 mm** from the block's foot to the in-bar (the model has 7). The block stands square: the gap to the key, about 2.6 mm, is the same at both ends. Turned about 3° the other way, the fuse no longer reaches over the key and nothing holds it down. Anything off: loosen, turn it back, tighten again. <!-- src: reviews/2026-12-24-cut-files-g.md, recheck --> <!-- src: worst_gaps17.py 24 Dec: 7.0 nominal, 2.5 worst case -->
8. Meter black on the shunt, red on the M10 nut, then red on the block's top stud. Write both down.
9. Lay one strip of Kapton over the fuse seat and the M10 nut. It stays until section 12.

**Check:** about 13 V at the M10 nut; 0 V at the top stud, or a small reading that sinks. The strip hides all bare metal but the top stud.
**Only three things ever go on the top stud,** all in section 12: the main fuse, the Z-strap and C02's thin **red** ring. C02's **black** ring there is a fire: it joins pack + to pack − through thin wire, with only the 250 A fuse to limit it. C11 or C13 there goes round the contactor, so the board couldn't switch it off. <!-- src: pin-check-AH section 4 -->
**If it's wrong:** The top stud reads 13 V: the block bridges its two sides. Take it off and don't use it. The orders hold no spare block.

You can stop here. Cardboard over the whole top.

![Main fuse block: which way the small stud lies, and the Kapton strip](fig/11_main_block.png)

### 11.11 Deck 2 with inverter and board
*README 9 · 35 min · live: main fuse block base (under Kapton) at pack +; shunt and − rail at pack −*

**Second person:** useful for the lowering: one holds the deck, one feeds leads.

**Why:** the leads that come up from the charger must be through the deck's corner before it lands.

**Have ready**
- [D5] ×4 Flat washer M4 (Bolt Depot 4514)
- [D3] ×3 Nylon pan head M4 x 10 (Bolt Depot 21903)
- Deck 2 with inverter, BMS board, fan, C06, both wires of C13 and the lower wire of C14 plugged in (from section 9)

**Tools:** Phillips screwdriver, multimeter, tape

1. Meter on DC volts between a red ring of C13 and the black ring of C14: below 1 V. Above that, wait: the inverter's capacitors are still charged. The 1 V is my own limit ⚠️.
2. Wrap the three rings in Kapton and tape these leads up over the board.
3. Put one washer on top of each of the four long posts. With the four underneath, they lift the deck clear of the charger. <!-- src: README step 9 -->
4. Check that C10 and C05 stand up free at the rear corner on the converter side, and that C12 is held to the rear. At the front, C15's three wires go up over the wall **in front of** the deck's place, 44 to 52 mm behind the front plate. Pull them forward if one has slid back: the deck would cut into it. <!-- src: README step 2, deck 2 front edge x 121 -->
5. Right way round: fan and red and black inverter plugs to the rear, inverter on the converter side. Hold deck 2 level. Let the fan ride on the deck; its lead is only 110 mm long. <!-- src: C09 sheet -->
6. Lower it straight down. As it nears the posts, feed C10 and C05 up through the cut-away corner.
7. The flex tail stays behind it, taped to the rear plate.
8. **Dry fit before any screw:** look under the deck at the four screw heads below the board posts. The model gives them 0.5 mm over the charger, and the charger's case may be 1 mm higher than drawn. <!-- src: README step 9 -->
9. Fit nylon screws on three posts, finger tight plus a quarter turn. The fourth post, 34 mm from the rear plate, stays empty for the relay. <!-- src: post (-132,-6) -->

**Check:** slide a paper strip between each of the four heads and the charger: it must move. The deck lies on all four posts without being pressed. No lead is pinched on any post, and C15's wires move freely in front of the deck's edge.
**If it's wrong:** A head touches: deck off, file that head flat, try again. The deck rocks: a washer has slipped off a post. The way back is three screws and a straight lift.

![Deck 2 going down with C10 and C05 coming up through the corner](fig/11_deck2.png)

### 11.12 Charger relay
*README 9a · 35 min · live: nothing you touch; shunt and − rail 50 mm away are pack −: cover them*

**Why:** the plugs go on first, with the relay in your hand. One small screw can't hold it against the push, which may take 100 N. They also can't go on after the flex tail is down: it leaves 2.6 mm. <!-- src: README step 9a -->

**Have ready**
- [RLY] ×1 Charger relay, TE V23134-B1052-C642 (Newark)
- [M7] ×1 Button head M4 x 12, stainless (Bolt Depot 6624)
- C10 with C05 (parked in 11.4), C11 (from section 6)

**Tools:** 2.5 mm hex key, pliers with smooth jaws

1. Push a push-on onto each kind of tab and pull it off by hand. It must grip firmly.
2. Right way round: relay on its side, metal ear flat on deck 2, the four tabs toward the converter side (9 o'clock). Read the pin numbers beside the tabs. Pin **87** is then on top in the middle, **30** below it in the middle, **85** low toward the rear, **86** high toward the front. <!-- src: model tab positions: 30 (-132, z285), 85 (-140.5, z288.7), 86 (-123.5, z298), 87 (-132, z302.7) -->
3. Bend the red leads C10 and C11 to shape before plugging: C10 comes up in a bow from below; C11 leaves the tab, turns up and back over the relay toward the strip side. No bend tighter than 13 mm radius. <!-- src: R 13.4 modelled = 3 x 4.46 -->
4. Hold the relay just above its place. Push C10 (yellow push-on with the white sense wire) onto **30**.
5. Take care with the blue one: all four tabs are the same size, and blue on 30 or 87 destroys the board's relay driver. Push C05's blue wire, marked 85, onto **85**. <!-- src: pin-check-AH section 4 --> Push its red wire, marked 86, onto **86**. <!-- src: C05 sheet -->
6. Push C11 onto **87** last. Lay its ring end along the strip side, wrapped in Kapton.
7. Pull each push-on lightly: none moves.
8. Lay the relay down. The hole in its ear goes over the empty post, 34 mm from the rear plate and 79 mm from the strip-side wall.
9. Fit the stainless screw through ear and deck. Snug, then **a quarter turn**, one finger on the relay. There is no maker's torque ⚠️.
10. If the ear's hole is wider than the screw head, put a spare M4 washer under the head.

**Check:** twist the relay by hand, a firm two-finger twist of about 1 N·m: it must not move. <!-- src: README step 9a --> Meter on ohms from C10's tab to C11's ring: open.
**If it's wrong:** A push-on slides on loosely: the tab is the narrow kind, 4.8 mm. Stop, the relay is the wrong version. The relay turns: a quarter turn more, no further; the thread is brass in nylon. Pins mixed up: check them against the number moulded beside each tab, not against the picture.

![Relay from the rear on the converter side, four tabs numbered with their wires](fig/11_relay.png)

### 11.13 Chassis reference wire on the board
*README 9b · 10 min · live: nothing you touch; shunt below at pack −: cover it*

**Why:** the board measures through this wire whether pack copper touches the shell.

**Have ready**
- [D9] ×1 Button head M3 x 8 (Bolt Depot 7219)
- C03, already on the rear plate (from section 9)

**Tools:** torque screwdriver, 2 mm bit

1. Untape C03 from the rear plate.
2. It leaves its ring toward the strip-side wall, loops back toward the middle, and comes to the board from the rear. Bends 6 mm or more. <!-- src: README 9b -->
3. Lay its ring on the board hole marked CHASSIS: the rear corner on the strip side. Sleeve at 6 o'clock, toward the rear.
4. Drive the steel screw straight down into the post, **0.5 N·m** ⚠️. This is the only metal screw on the board. <!-- src: docs/torque.md line 29 -->

**Check:** ohms from the screw head to the bare thread of the front earth stud: below 1 Ω after subtracting the probe leads (my own limit ⚠️). The wire doesn't cross the fan's place.
**If it's wrong:** Open: a ring sits on powder coat, or the crimp failed. The post is plastic: if the screw spins, it is stripped, and there is one spare post.

### 11.14 Fan, then the rear earth leads
*README 10 · 30 min · live: shunt and − rail at pack −: cover them; all else dead*

**Why:** the rear earth leads move only now, because the decks had to pass them.

**Have ready**
- [S9] ×4 Fan screw M5 x 10, for plastic (McMaster 99461A977)
- Fan on cable C09, riding on deck 2 (from section 9)

**Tools:** torque screwdriver, Phillips no. 2 bit, tape, thin plastic stick

1. Right way round: the side that **blows** faces the pack. Find it by running the fan on 12 V on the bench; use an arrow on the frame only if it agrees. Air goes into the box. <!-- src: README step 10 -->
2. Stand the fan against the rear plate, in the middle, lead toward the converter side. Its top edge is 8 mm below the wall top. <!-- src: model fan z 230-310 -->
3. Lead C09 forward over the relay to its plug on the inverter. Nothing may hang into the blades.
4. From outside, start all four screws straight. They cut their own thread.
5. Tighten to **0.7 N·m**. The maker's maximum is 0.74 N·m. <!-- src: docs/torque.md line 27 -->
6. Untape the two rear earth leads. Press each one down into the corner behind the module's end plate.
7. The one on the converter side goes **under** the flex tail. Lift the tape on the tail's edge, press the lead in, tape again.

**Check:** hold a paper strip outside when the fan next runs: it is drawn to the grille. Now turn the fan with a plastic stick: a full turn, no sound. Both earth leads leave their rings inward and down.
**If it's wrong:** The fan is the wrong way round: take it off and turn it. Its holes stand a second cut only if the screw finds the old thread: turn it backwards until it clicks in, then forward. The pack of 25 screws gives plenty of spares; there is no spare fan.

![Fan from the rear: direction of air, four screws; earth lead under the flex tail](fig/11_fan.png)

### 11.15 Lay the flex tail down
*README 11 · 5 min · live: the taped flex end carries up to 13 V*

**Why:** it had to stand up until the deck, the fan and the relay's plugs were in.

1. Untape the tail from the rear plate. Keep the Kapton on its end.
2. Lay it forward beside the fan, on the converter side, toward the small flat connector marked CELLS at the board's rear edge. Let it make its own wide curve.
3. Tape its end down on the board, beside the connector. **Don't plug it in.** J1 goes in after the Z-strap, in section 12.

**Check:** no gold showing on the end, no crease, the tail clear of the fan and the relay's push-ons.
**If it's wrong:** A crease or a tear: stop, measure all five lines from the end to their bars before going on. A new flex means taking everything off down to the module.

You can stop here. Cardboard over the top.

### 11.16 Second inverter − lead, rail end
*README 12 · 10 min · live: the − rail is pack −; the + rail 11 mm beside it is dead*

**Why:** this screw is first because the lead later hangs over it.

**Have ready**
- [S1] ×1 Button head M4 x 6 (Bolt Depot 6620)
- [S19] ×1 Conical spring washer M4 (McMaster 91477A141)
- C14, the wire marked UPPER, 290 mm (from section 6)

**Tools:** torque screwdriver, 2.5 mm bit

1. Find the threaded hole in the − rail: on the wall side of the SB175, 120 mm from the rear plate and 19 mm from the strip-side wall. <!-- src: node C (-45.5,-66.5) -->
2. Lay the small ring flat on it. Sleeve at half past twelve: forward and a little toward the strip-side wall, away from the + rail.
3. Right way round: the spring washer's hollow side faces the ring. Then the screw.
4. Tighten to **1.2 N·m** ⚠️, holding the sleeve. Paint a stripe. This is an estimate for 3.2 mm of copper thread, with no maker's value behind it. It is also the top of the small torque screwdriver's range. <!-- src: README step 12 (reviewer's estimate); docs/harnesses.md 3b C14; no row in docs/torque.md; T1 0.1-1.2 -->
5. Leave the wire pointing forward. Its way back crosses the next nut.

**Check:** at least 10 mm from ring and sleeve to the + rail; the model has 10.8 mm. At least 7 mm to the wall; the model has 8.7 mm. The washer lies flat, with no rocking. <!-- src: clearance.txt; route table -->
**If it's wrong:** The ring has turned toward the + rail: loosen, turn back, tighten again. The thread strips: stop. This rail comes out only with the whole bay.

### 11.17 Charger leads
*README 12a · 10 min · live: node B is pack −; the fuse block is dead*

**Why:** C12 goes under the inverter's ring on node B, so the node's nut waits for step 11.18.

**Have ready**
- C11, on relay pin 87 since 11.12; C12, on the charger since 11.4

**Tools:** torque wrench, deep socket for the supplied nut (13 mm ⚠️ not published, try it first), paint pen

1. Lead C11 from the relay across the rear, along the narrow shelf of deck 2 between the SB175 and the inverter, then round to the strip side.
2. Take the nut off the fuse block's outer stud (30 A). Put C11's ring on the fuse, sleeve at 4 o'clock, then the nut.
3. Tighten to **7.5 N·m**. Never more than 8.47 N·m. Paint a stripe. <!-- src: docs/torque.md line 12 -->
4. Lead C12 from the charger up at the rear, past the end of deck 2 to the strip-side wall, forward along that wall, then in to node B. That is the bolt at the front end of the shunt, 85 mm from the rear plate and 26 mm from the strip-side wall.
5. Put C12's ring on node B, sleeve at half past twelve. **No nut yet:** another ring comes on top.

**Check:** C12 runs in the gap between bay and wall without being squeezed. Pull C11's ring: it doesn't turn. C11 is on the outer stud of the double fuse block, not on the main fuse block. C12 is on node B, not on the main − joint.
**If it's wrong:** C11 is too short to reach: it runs on the wrong side of the SB175.

### 11.18 Inverter leads
*README 13 · 35 min · live: node B is pack −, and with it the inverter − once step 5 is done; the fuse block is dead*

**Why:** the rings are stacked in one order and at fixed hours, so that no sleeve lies on another and none comes near the inverter's case.

**Have ready**
- [J10] ×1 Flat washer M8 (Bolt Depot 4518)
- [J6] ×1 Nut M8 (Bolt Depot 4778)
- [C5] ×2 Cable tie 100 mm (DigiKey)
- C13 and C14, hanging on the inverter since 11.11

**Tools:** torque wrench, 13 mm deep socket no more than 18 mm outside, socket for the supplied nut, paint pen, cutters

1. Take the nut off the inner stud (50 A). C13's **upper** wire, 280 mm, runs along the **wall side** of the SB175. Put its ring on the fuse first, sleeve just past 5 o'clock.
2. C13's **lower** wire, 340 mm, runs on the shelf between the SB175 and the inverter, beside C11, and makes one loop above the fuse block's rear end. Put its ring on second, sleeve at 7 o'clock.
3. C02's **orange** ring (LOAD+) goes on last, on top, sleeve a little past 10 o'clock, between the inverter and the charger fuse. <!-- src: rings 203, 147, 52 degrees; README step 13 -->
4. Fit the supplied nut and tighten to **7.5 N·m**, holding all three sleeves. Paint a stripe.
5. C14's **lower** wire, 170 mm: ring on node B on top of C12's ring, sleeve just past 8 o'clock.
6. Then washer and nut on node B, **8 N·m** ⚠️, both sleeves held. Paint a stripe. The socket passes 1.0 mm from C12's wire: press the wire toward the wall. <!-- src: docs/torque.md line 19; C12 sheet -->
7. Now bend the wire from 11.16 back over its screw toward the rear. Plug its black housing into the **upper black** place on the inverter until it clicks.
8. **Third meter reading.** It finds a red and a black plug swapped at the inverter. It can't be taken before those plugs go in, because the fault only exists with both in and all rings on. This is the first moment, and nothing can feed this copper until section 12. Meter on DC volts first, red on the inner stud (50 A), black on node B's nut: below 1 V. Then ohms, same places, for 10 s: reading ____. It may start low and climb while the inverter's capacitors charge. It must not stay at 0 Ω. <!-- src: pin-check-AH section 1 reading 3; 1 V and 10 s are ours -->
9. Tie C11 and C13's lower wire together to the shelf in two places, through the pairs of small holes in deck 2: 119 mm and 156 mm from the rear plate. Heads up, snug, not biting into the wire. <!-- src: harness17_ties.json shelf (-47), (-10) -->

**Check:** three rings under the 50 A nut, one under the 30 A nut, two under node B's. At least one full thread shows above each nut. The third reading climbs, or is high from the start. Inner stud: two thick red rings and the thin orange one. Outer stud: one thick red ring. Red sits with red and black with black at the inverter. Pull each of the four plugs lightly.
**If it's wrong:** A ring rode up on another: loosen the nut, lay the sleeves at their hours, tighten again. No thread above the nut: stop, and check that nothing but one fuse and three rings is under it. The third reading stays at 0 Ω: a red and a black plug are swapped at the inverter, or a red ring is on node B. Follow each wire by hand from its plug to its ring.
**Stop if:** the third reading is a steady 0 Ω, or a red and a black plug are swapped at the inverter. Switched on like that, the 50 A fuse or the inverter's own fuses blow and the inverter is dead.

![Copper strip from above: every ring with its clock direction and order](fig/11_rings.png)

### 11.19 Gate: the board's supply cable C02, before its plug J3 goes in
*README 14 · 15 min · live: shunt, − rail and node B at pack −; main fuse block base at pack + under Kapton; all three C02 rings should be dead or at pack −*

**Why:** C02 has three rings that fit the same studs. Its **black** ring on the main fuse block's top stud is a **fire**: thin wire from pack + to pack − through the board, and only the 250 A fuse limits it. **Red and orange swapped** is a fire risk too: pack + feeds the inverter side through the board, a small resistor and two diodes run beyond their ratings, and no fuse opens. The board can't warn you of either. These readings can. <!-- src: pin-check-AH sections 1 and 4 -->

**Have ready**
- C02, its black ring on the main − joint (from 11.9), its orange ring on the 50 A stud (from 11.18), its red ring loose in Kapton

**Tools:** multimeter with thin probe tips, torch

Hold the plug with the wires toward you and the latch on top. Then pin 2 is bottom middle, pin 4 top right and pin 6 top left. Seen from the front, where the probe goes in, left and right change places: pin 4 is top left and pin 6 top right. Go by the wire colour as well. Touch each contact from the front of the plug, without forcing the probe in. Volts first, because the ohm range doesn't belong on a live point.

| Check | How | Limit | Reading |
|---|---|---|---|
| Main fuse block's top stud | look | bare: no ring on it, no 250 A fuse, no strap | reading ____ |
| Pin 6, black, volts | DC volts, pin 6 to the nut of the main − joint | 0 V | reading ____ |
| Pin 4, orange, volts | DC volts, pin 4 to the nut of the main − joint | below 1 V | reading ____ |
| Pin 2, red, volts | DC volts, pin 2 to the nut of the main − joint | below 1 V | reading ____ |
| **Black is on pack −** | ohms, pin 6 to the nut of the main − joint | under 1 Ω | reading ____ |
| **Black is not on the fuse block** | ohms, pin 6 to the main fuse block's top stud | open | reading ____ |
| **Orange is on the inverter's stud** | ohms, pin 4 to the inner stud (50 A) of the double fuse block | under 1 Ω | reading ____ |
| **Red is the loose ring** | ohms, pin 2 to the loose ring, through a lifted corner of its Kapton | under 1 Ω | reading ____ |
| Red to orange | ohms, pin 2 to pin 4 | no steady short | reading ____ |
| Red to black | ohms, pin 2 to pin 6 | no steady short | reading ____ |
| Orange to black | ohms, pin 4 to pin 6 | may start low and climb slowly, as the inverter's capacitors charge; no steady short | reading ____ |

<!-- src: sheet C02 rev AH: 2 = B+ red, 4 = LOAD+ orange, 6 = GND black, 1/3/5 empty; pin positions: section 6 plug table (6, 5, 4 over 3, 2, 1); pin-check-AH section 1 reading 1; 1 V limit is ours -->

Any box outside its limit: stop, and don't plug J3 in, now or later, until all eleven boxes are right.

**Check:** eleven boxes filled in, all inside their limits. Close the Kapton on the red ring. From now until section 12 no ring of C02 is moved. If one is, do this gate again.
**If it's wrong:** Pin 6 isn't on the main − joint: follow the black wire by hand from plug to ring, and move the ring. That nut then needs its **8 N·m** and a new stripe. Pin 4 reads open and pin 2 reads the inner stud: red and orange are swapped on the studs or in the plug. Move the rings if the colours at the studs are wrong. If the colours are right, the plug is wired wrongly, and the cable goes back to the vendor. There is no spare C02. Orange to black stays near 0 Ω: go back to the third reading's faults in 11.18.
**Stop if:** pin 6 shows any steady voltage. Hands off, and find out where the black ring sits before you touch the plug again.

![C02's plug from the wire side, with pins 2, 4 and 6 and where each ring belongs](fig/11_c02_gate.png)

### 11.20 Signal plugs J2 to J7
*README 14 · 35 min · live: C02's black wire is pack −; every B+ and LOAD+ wire is dead*

**Why:** all these go in with the Z-strap out and the B+ ring wrapped. The plugs with a B+ pin must never be pushed in or pulled out live. <!-- src: README "Before you plug anything" -->

**Have ready**
- [V08] ×1 Cable C08, LED board (cable vendor)
- C01, C02, C04, C05, C06, in the pack already (from sections 6 and 9 and the steps above)

**Tools:** torch, multimeter with thin probe tips

Right way round, for every plug: latch side **up**, straight in, level with the board, until it clicks. Then pull lightly. <!-- src: layout-guidelines J202-J208: latch on top --> Read the label on the cable against the marking on the board first. J4, J7 and J8 are the same size, and only the label tells them apart.

The order is J2, J3, J5, J6, J4, so that a wrong header is already full or a cable is left without a home. J7 went in on the bench, J1 follows after the Z-strap, and J8 comes last of all with the lid. <!-- src: pin-check-AH section 1 -->

**Before anything of the pack touches the board** (this includes a ring to the case): supply off, simulator off, USB unplugged for at least 10 s, and the **pack program** on the board, not the bench program. Its name and the date it was loaded: `____`. If you aren't sure which program is on it, stop and load the pack program again (step 7.38a). <!-- src: bringup.md a3f7ae3a step 22 -->

1. **J2**, strip-side edge near the rear, 8-way: C01 from the shunt. Its table in step 6.23 must be filled in first: it goes by signal, because the shunt's old plug numbers its last four pins differently. Its eight wires rise from the shunt between the main − joint and node B.
2. **J3**, strip-side edge near the front, 6-way: C02. Only if every box of the gate in 11.19 is inside its limit, and no ring has been touched since. The black wire runs from the main − joint along the strip side, over node B and past the contactor.
3. C08, label "LED ONLY", LED board end first: straight **down** into the header on the back of the LED board, at the front corner on the strip side. With that end in, the other can't reach a wrong header that would harm the LEDs.
4. **J5**, the near neighbour of J3 at the front corner, 4-way: the other end of C08. The two housings are only 1.2 mm apart in the model, so press the latch from above.
5. **Second meter reading: C05 at its plug, before it goes in.** It finds a push-on on the wrong relay tab. Blue on 30 or 87 would destroy the board's relay driver. Meter on DC volts first, pin 1 and pin 3 to the main − joint: below 1 V. Then on ohms.

| C05 plug | Wires | Limit | Reading |
|---|---|---|---|
| pin 1 to pin 3 | red to blue, through the relay coil | about 90 Ω | reading ____ |
| pin 5 to pin 1 | white to red | open | reading ____ |
| pin 5 to pin 3 | white to blue | open | reading ____ |

<!-- src: sheet C05 rev AH: 1 = coil 86 red, 3 = coil 85 blue, 5 = AC_SENSE white, 2/4/6 empty; coil 90 ohm: spec/interface.md charger stop, docs/converters.md -->

6. **J6**, converter-side edge near the rear, 6-way, yellow label "RELAY J6": C05. Then look at **J7** beside it, 2-way, "INV REMOTE": C06, plugged on the bench, is still home.
7. **J4**, middle of the strip-side edge, about 70 mm behind J3, 2-way, "GV14 COIL": C04 from the contactor. **Before it goes in, check by eye:** the wires in your hand are **red and black**, and J7 already holds **white and brown**. No meter reading can do this, because no maker's value exists for the coil through its electronics. J6 must be full too: the white and brown plug would also enter it. <!-- src: pin-check-AH sections 3 and 5 --> In any later service it comes out first.
   - **First measure the plug, still loose in your hand.** Why: its black wire is the one the board pulls to minus to close the contactor. Pinched against pack − or the case, it holds the contactor closed, and neither the board nor the button can open it. Meter on DC volts first: below 1 V everywhere. Then on ohms:

| C04 plug, not plugged in | Limit | Reading |
|---|---|---|
| pin 2 (black) to the main − joint | open | reading ____ |
| pin 2 (black) to bare metal of the case | open | reading ____ |
| pin 1 (red) to the main − joint | open | reading ____ |
| pin 1 (red) to bare metal of the case | open | reading ____ |

   - Any reading that isn't open: don't plug it in. Find the pinched spot first. Look along both wires from the contactor to the board: no sharp edge, no screw head, nothing pressing on them.
<!-- src: pcb agent, 24 Dec, message 1844 point 6 (X2 to pack minus closes the contactor, Q801 and Q802 can't open it); sheet C04: 1 = X1 red, 2 = X2 black; the coil is separate from the contacts, so an unplugged C04 floats -->

8. Leave the 2-way header J8 at the rear edge empty. It is for the lid button, in section 12.
9. Leave the wrapped B+ ring lying toward the main fuse block, not on it.
10. Set the meter back to **DC volts** now, before anything else is touched.
11. **Count the empty headers.** J2 to J7 are all full. Only J1 (CELLS) and J8 (BUTTON) are empty.
12. **Read each cable's label against the name printed on the board at its header.** Read, don't remember:

| Header | Printed on the board | Label on the cable | Wires at the plug | Same? |
|---|---|---|---|---|
| J2 | SHUNT | SHUNT J2 | eight thin wires | reading ____ |
| J3 | PACK | POWER J3 | red, orange, black | reading ____ |
| J4 | GV14 COIL | GV14 COIL J4 | **red and black** | reading ____ |
| J5 | LED BOARD | LED ONLY, J5 | red, orange, two black | reading ____ |
| J6 | CHG RELAY | RELAY J6 | red, blue, white | reading ____ |
| J7 | INVERTER | INV REMOTE J7 | **white and brown** | reading ____ |

<!-- src: names: bms.kicad_pcb F.SilkS texts beside J202 to J207; labels: cable sheets C01, C02, C04, C05, C06, C08 rev AH; check asked for by the harness and board agents, 24 Dec -->

Counting alone misses one mistake: J4 and J7 swapped. Every header is then full, but up to 14.6 V lands on the inverter's remote pins. The quick tell: red and black go to GV14 COIL, white and brown go to INVERTER. Blue and black is the button, for section 12. <!-- src: pin-check-AH sections 1 and 3 -->

**Check:** six plugs home, six latches caught, only J1 and J8 empty, three C05 readings inside their limits, six labels matching. Do this before the B+ ring and the Z-strap go on in section 12.
**If it's wrong:** J4 and J7 are swapped: pull both now, while everything is dead, and put each where its label says. C05 pin 1 to 3 doesn't read about 90 Ω: the red or blue push-on is off, or on the wrong tab. Put it right before J6 goes in; blue on 30 or 87 destroys the board's relay driver. Pin 5 reads about 90 Ω or less to pin 1 or 3: the white wire is on a coil tab. A plug won't go in: it is upside down or it is the wrong one. Don't force it. A wire slides out of a housing: its contact didn't latch. Push it in from behind until it clicks; if it won't hold, bend the contact's small tongue out a little.

![Board from above: J1 to J8 with label, wire colours and latch side](fig/11_plugs.png)

### 11.21 Antenna cable on the board
*README 14 · 10 min · live: board ground is pack −; the antenna cable's outer metal becomes pack − as soon as it is plugged*

**Why:** the plug on the board is tiny, so the tape takes every pull.

**Have ready**
- [P16b] ×1 Antenna cable, 300 mm, CSI-RGFB-300-UFFR (DigiKey)

**Tools:** Kapton, a 15 mm rod

1. Wrap the whole threaded jack in Kapton **first**. Bare, it is pack − metal hanging over pack +.
2. Hold the tiny round plug square over its socket on the ESP32 module, in the middle of the board. Press straight down once until it snaps. It is rated for only 30 matings. <!-- src: README step 14 -->
3. Lead the cable toward the strip-side edge. No bend tighter than 7.5 mm radius: lay it round the 15 mm rod.
4. Stick it to the bare board with a strip of Kapton, less than 40 mm from the plug, so a pull never reaches the plug.
5. Tape the wrapped jack end to the top of the board, away from the fuses. It stays there until section 12.

**Check:** the plug sits level and turns on its socket without lifting. The cable doesn't move at the plug when you tug beyond the tape.
**If it's wrong:** The plug sits crooked: lift it straight up with a fingernail under its edge and press again. Never pull on the cable. There is no spare cable in the orders.

![Antenna cable over the board, tape strip and wrapped jack; the chassis wire at the rear corner](fig/11_antenna.png)

### 11.22 Ties
*README 14 · 20 min · live: strip at pack −, main fuse block base at pack + under Kapton: cover both*

**Why:** a loose lead can reach the fan or rub through on an edge.

**Have ready**
- [C5] ×10 Cable tie 100 mm (DigiKey)

**Tools:** flush cutters, held so the cut end can't fly into the pack

1. Follow the tie table below. Ties 1 to 4 are on already. Now make 5 to 14.
2. Snug, not tight: a tie must slide with a firm push along a signal cable.
3. Turn every head up or inward, never toward the lid's edge. Cut flush.
4. Catch and count every cut end: ten.

**Check:** ten tails in your hand. No cable touches the contactor's nuts, the fan blades or a sharp plate edge. The B+ wire has slack: its ring must still reach the main fuse block's top stud.
**If it's wrong:** cut the tie and make a new one. 50 are bought.

#### All ties in the pack

| Tie | Step | Holds | Where |
|---|---|---|---|
| 1 | 11.4 | C15 | 36 mm from the front plate, 15 mm from the converter-side wall, 61 mm below the wall top |
| 2 | 11.4 | C15 | 33 mm from the front plate, 31 mm from the converter-side wall, 33 mm below the wall top |
| 3 | 11.18 | C11 with C13 lower | shelf of deck 2, first hole pair, 119 mm from the rear plate |
| 4 | 11.18 | C11 with C13 lower | shelf of deck 2, second hole pair, 156 mm from the rear plate |
| 5 | 11.22 | C02 red (B+) | round the front board post nearest the strip, 68 mm from the front plate, 6 mm below the wall top |
| 6 | 11.22 | C01 | 61 mm from the rear plate, 53 mm from the strip-side wall, 25 mm below the wall top |
| 7 | 11.22 | C01 | 79 mm from the rear plate, 27 mm from the strip-side wall, 9 mm above the wall top |
| 8 | 11.22 | C04 | 26 mm from the front plate, 10 mm from the strip-side wall, 37 mm below the wall top |
| 9 | 11.22 | C04 | 46 mm from the front plate, 12 mm from the strip-side wall, 11 mm above the wall top |
| 10 | 11.22 | C04 | 101 mm from the front plate, 13 mm from the strip-side wall, 7 mm above the wall top |
| 11 | 11.22 | C04 | 148 mm from the front plate, 19 mm from the strip-side wall, 10 mm above the wall top |
| 12 | 11.22 | C08 | 65 mm from the front plate, 32 mm from the strip-side wall, level with the wall top |
| 13 | 11.22 | C08 | 25 mm from the front plate, 27 mm from the strip-side wall, 13 mm above the wall top |
| 14 | 11.22 | C06 | 73 mm from the rear plate, 25 mm from the converter-side wall, 6 mm above the wall top |
| 15, 16 | section 12 | C07, lid button | 40 mm and 30 mm from the rear plate, 48 mm and 87 mm from the strip-side wall |
| 17 | section 12 | C15 with the long earth lead | 28 mm from the front plate, 41 mm from the converter-side wall |
| 18 | section 12 | C16, three leads | within 20 mm of the outlet's lugs |
| 19 | section 12 | antenna cable coil | under the jack in the lid |
| 20 | | | the design counts 20; only 19 places are defined ⚠️ |

<!-- src: cad/harness17_ties.json (positions converted; tie 17 as of 24 Dec), README 17k for the coil tie; count 20 from docs/hardware-bom.md C5 -->

![Top view with ties 1 to 14 marked](fig/11_ties.png)

#### Every lead in the pack

Lengths are the finished cable lengths. "Past" is the order in which the lead meets things.

| Lead | From | To | Runs past | Length |
|---|---|---|---|---|
| C01, 8 wires | shunt (soldered) | J2 | up from the shunt, toward the strip-side wall, back in to the board edge | ⚠️ as built |
| C02 red (B+) | main fuse block, top stud | J3 pin 2 | up past the front board post, under the board's front corner | 162 mm |
| C02 orange (LOAD+) | 50 A stud, top ring | J3 pin 4 | forward between the inverter and the 30 A fuse, then up | 150 mm |
| C02 black | main − joint | J3 pin 6 | rear end of the shunt, over node B, strip side of the SB175, over the fuse block, beside the contactor | 380 mm |
| C03 green/yellow, thin | rear plate, strip side | CHASSIS hole on the board | loop toward the middle above the fan | 140 mm |
| C04 red, black | contactor coil | J4 | strip-side wall by the contactor, over it, back along the strip side | uncut coil lead plus 130 mm |
| C05 red | relay 86 | J6 pin 1 | up on the converter side | 140 mm |
| C05 blue | relay 85 | J6 pin 3 | up on the converter side | 170 mm |
| C05 white | relay 30, with C10 | J6 pin 5 | up on the converter side | 160 mm |
| C06 white, brown | inverter CN301 | J7 | down behind the board on the converter side | 170 mm |
| C07 blue, black | lid button | J8 | section 12 | 300 mm |
| C08 red, orange, 2 black | J5 | LED board, from above | over the contactor to the front corner | 160 mm |
| C09 red, black | fan | inverter CN100 | over the relay, under the board | 110 mm |
| C10 red, thick | charger V+ | relay 30 | up through the cut-away corner of deck 2 | 130 mm |
| C11 red, thick | relay 87 | 30 A stud | over the relay, shelf between SB175 and inverter, round to the strip side | 390 mm |
| C12 black, thick | charger V− | node B, lower ring | up at the rear, strip-side wall gap, back in | 280 mm |
| C13 lower, red, thick | inverter + lower | 50 A stud, middle ring | shelf between SB175 and inverter, one loop | 340 mm |
| C13 upper, red, thick | inverter + upper | 50 A stud, lowest ring | wall side of the SB175 | 280 mm |
| C14 lower, black, thick | inverter − lower | node B, upper ring | short, down past the deck's rear end | 170 mm |
| C14 upper, black, thick | inverter − upper | − rail, M4 screw | up and over node B, wall side of the SB175, loop back to the rail | 290 mm |
| C15, mains in | charger plug | lid inlet, already on it | outside the front long post, up by the front corner; until section 12 over the converter-side wall, inlet outside | 350 mm, earth 460 mm |
| C16, mains out | inverter CN500 | lid outlet | section 12 | 280 mm, earth 300 mm |
| C17, 3 short earth leads | walls | front and rear plates | in the corners | 125, 120, 120 mm |
| C17, chassis lead | front stud | lid stud | section 12; coiled on the front plate now, ring on | 400 mm |
| Antenna cable | ESP32 | jack in the lid | over the board to the strip side | 300 mm |

<!-- src: lanes/pcb/cables/sheets REV AH lengths; routes from cad/harness17_paths.json and docs/harnesses.md 3b -->

### 11.23 Inspection before closing
*README 14, before 15 · 30 min · live: shunt, − rail, node B, main − joint and board ground at pack −; main fuse block base at pack + under Kapton*

**Why:** this is the last look with the main fuse out. In section 12 everything here comes behind 250 A.

**Tools:** torch, mirror, plastic ruler, multimeter. No metal ruler or caliper in here.

1. **Nothing loose.** Count tools, screws, cut tie ends and tape scraps. Shine the torch between the decks from all four sides. Don't tip or shake the pack.
2. **Each plug, pulled lightly:** J2, J3, J4, J5, J6, J7, the LED plug, CN100, CN301, four on the inverter's DC side, four on the relay, C15's plug at the charger.
3. **Each stripe seen, unbroken:** main − joint, main fuse block M10, node B, 50 A stud, 30 A stud, − rail screw.
4. **Fuses:** 50 A beside the SB175, 30 A beside the contactor, no 250 A fuse in the pack, both glass fuses in their clips on the board.
5. **Covers still on:** flex end, B+ ring, main fuse block seat and nut, contactor A1 nut, antenna jack.
6. **+ to −: at least 10 mm.** Look here:
   - small ring on the − rail against the + rail: 10.8 mm in the model, the tightest place in the pack
   - the two rails beside each other under the SB175: 11.9 mm
7. **Pack copper to metal: at least 7 mm.** Look here:
   - + pack bar to the nearest deck 1 standoff: 7.6 mm (torch, through the deck window)
   - small ring on the − rail to the strip-side wall: 8.7 mm
   - the 7 o'clock ring on the 50 A stud to the inverter's case: 8.9 mm
   - shunt to the strip-side wall: 8.9 mm
8. **Mains to low voltage: at least 6 mm.** Look here: C15 to the place of the Z-strap, near the front: 6.4 mm in the model with the lid on. Now C15 still goes up the converter-side wall with the inlet hanging outside, so you look again in 12.25, as the lid goes down. Nothing thin may lie against C15.
9. **Earth leads:** every ring near the wall top points inward and down, none stands above the wall top or outward. The lid's edge passes 3.9 mm from them.
10. **Height:** measure up from the wall top with the plastic ruler. Apart from the SB175 and the two plates, nothing stands more than 19 mm above it. The lid clears the highest header by 1.0 mm.
11. **Coil cable C04 once more, now that its four ties are on.** A tie is what pinches a wire. Press the latch, pull **J4** out, and measure at the loose plug, on ohms. Then J4 back in until it clicks, red and black wires, printed name GV14 COIL.

| C04 plug, not plugged in | Limit | Reading |
|---|---|---|
| pin 2 (black) to the main − joint | open | reading ____ |
| pin 2 (black) to bare metal of the case | open | reading ____ |

   Not open: leave J4 out, cut the four C04 ties one at a time and measure after each. The one that clears it sat on the pinched place. <!-- src: pcb agent, 24 Dec, messages 1844 and 1871; ties 8 to 11 above -->

<!-- src: versions/v17-option-d/clearance.txt; README 15a -->

| Reading | Red probe | Black probe | Limit | Reading |
|---|---|---|---|---|
| Pack at the main fuse block | M10 nut (lift the Kapton corner, close it again) | main − joint | about 13 V, as in 11.1 | reading ____ |
| Top stud dead | main fuse block top stud | main − joint | near 0 V | reading ____ |
| SB175 dead | contact marked + | contact marked − | near 0 V | reading ____ |
| Shell against + | M10 nut | front earth stud | no steady full pack voltage | reading ____ |
| Shell against − | front earth stud | main − joint | no steady full pack voltage | reading ____ |

**Check:** every line ticked, five readings written down.
**If it's wrong:** A steady 13 V between the shell and one pole means the other pole touches the shell. Find it before you go on. The board's own leak detector and the LED board's fused ground can pull the shell weakly toward pack −, so a reading that wanders or sinks isn't a fault by itself ⚠️.
**Stop if:** a distance is under its limit, or anything rattles.

![The five tight places from above, each with its distance](fig/11_tight_spots.png)

Next: section 12, starting with the main fuse and the Z-strap.
