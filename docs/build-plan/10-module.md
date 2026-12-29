# 10. Cell module

At the end you have the finished module on the bench: eight cells clamped between two aluminium plates, all five copper bars on, the sense flex screwed down, every nut tightened twice. **From step 10.8 on it is live and has no fuse.** Finished before you start: section 5 (cells sorted), section 7 (five thermistors on the flex) and section 9 (bars tapped, nuts and LED standoffs in the end plates, power bay with its own 24 h wait behind it, bay standoffs on deck 1).

Work: 505 minutes in all, in two sittings or more, with a 24 h wait near the end. Safe places to stop: after 10.1, 10.2, 10.4 and 10.6, and after 10.10 (that is the 24 h wait). Don't stop in the middle of 10.8 or 10.9. If you stop between the gate 10.7 and 10.8, do the gate again.

**The 24 h wait** after 10.10 is **our own rule**, not a maker's. EVE's specification doesn't mention one, and the cell seller gave no tightening figures at all. <!-- src: docs/torque.md "Order" line; EVE PBRI-LF105-D06-01 rev E has no retorque text --> It is there because split washers, copper and the glue in the flex settle in the first day. <!-- src: docs/torque.md row 2, adhesive creep --> The number 24 is a custom, not a measurement ⚠️. Don't shorten it: deck 1 hides these nuts for good. One wait covers all of them, because it starts when the **last** screw is tight.

Rear, front, near side and far side are as in section 5: rear end at your left, front end at your right, near side next to you. Section 11 calls the near side the **strip side (−y)** and the far side the **converter side (+y)**. "Position 3" is the third cell from the rear.

**Rules for every step from 10.3 on**
- Rings, watch, bracelets off. Safety glasses on. <!-- src: README "Before you touch the cells" -->
- With all bars on, about 13 V stands on bare copper. A spanner across the ends would carry about 16 kA (estimate): it welds on or sprays molten metal. 13 V doesn't shock dry skin. The danger is burns and eyes. <!-- src: README "Before you touch the cells" -->
- Tape the shaft of every spanner, socket and screwdriver. Only the tip stays bare. <!-- src: same -->
- **Covers:** two of the four spare cell spacers are the right size for this, 130 × 195 mm clear film. <!-- src: versions/v17-option-d/bom.md mylar_spacers, 13 bought, 9 used --> Call them cover A and cover B. Keep the other two for step 10.4. Everything you aren't working on lies under a cover or under cardboard.
- One bar open at a time. Never lay a tool on the module. Tools go on a tray behind you.
- **A tool falls on the module:** hands off, face away. If it lies still and nothing sparks, push it off with a dry wooden stick, never with your fingers. If it is welded on or glowing, don't grab it. Knock it off with the stick if you can do so in a second, otherwise leave the room and call the fire service. Afterwards, check every film, cell and bar near it before you go on.

| After step | Live metal | Voltage |
|---|---|---|
| 10.3 to 10.7 | each cell's own two studs | 3.2 V |
| 10.8 | pack bar − and pack bar +, each on its own pair | 3.2 V |
| 10.9, first bar | near studs 1 and 2 against near studs 3 and 4 | 6.4 V |
| 10.9, second bar | near studs 5 and 6 against pack bar + | 6.4 V |
| 10.9, bar B, and always after it | pack bar − against pack bar + | 12.9 V |
| 10.10 | also the flex: its five screws, and the bare fingers at the end of its tail | up to 12.9 V |

<!-- voltages: 2 and 4 x 3.22 V; circuit solved from the STL holes, see the comment in section 5 step 5.3 -->

### 10.1 Dry run, with the cells still in their box
*No README step · 45 min · live: nothing on the bench; the cells stay closed in their box*

**Why:** steps 10.8 to 10.10 happen over bare copper that no switch turns off. Your hands should know every move before that, and a tool that doesn't fit should show now.

**Have ready**
- The three series bars, tapped (from section 9), the two pack bars, the flex (from section 7), cover A, cover B, cardboard
- One spare M6 rod, one plain M6 nut, one flat and one split washer. They go back into their bags afterwards

**Tools:** every tool of 10.8 to 10.10, taped as in step 2.5; vise; a sheet of cardboard at least 350 × 200 mm; ruler; pencil.

1. Draw the cell tops on the cardboard: two rows of eight dots, the rows **67 mm** apart, the dots in each row **36.7 mm** apart. <!-- src: EVE rev E Table 2, pole distance 67 ±1 mm; pitch: (291.4 + 7 x 0.254) / 8 = 36.65, rounded --> Number them 1 to 8 from the left. Write REAR at the left, FRONT at the right, NEAR on your side, FAR on the other. Write + and − beside every dot, copied from the table in step 5.3.
2. Lay the bars on the dots in their real order: pack bar −, pack bar +, the first bar A, the second bar A turned over, bar B last. Use the table in 10.9. Every hole must sit over its dot, and the three small tapped holes must all point at the middle.
3. Name aloud what each bar joins: always the + of one pair with the − of the next. A bar that joins + and − of the **same** pair is a short.
4. Lay the flex on top and find its five rings by their print. Then lift it off again.
5. Take all the bars off and do it again as if it were live: cover on, open one bar's place, bar on by its edges, probes on, read aloud what the meter should show, cover back.
6. Clamp the spare rod upright in the vise. Put a flat washer, the split washer and the plain nut on it, over a wood block with a hole or a second nut below.
7. Tighten it with the large torque screwdriver, adaptors and deep 10 mm socket at **4.0 N·m**, three times. Learn the click, and how little the nut still moves.
8. Check that the taped socket reaches the nut and that the tape doesn't touch the rod's thread.
9. Rehearse the bad moment: a tool falls on the module. Hands off, face away, wooden stick. Know where the stick lies.

**Check:** you have done step 5 of this list once from start to end without looking anything up and without laying a tool on the cardboard.
**If it's wrong:** Every series bar fits any four neighbouring studs, so fitting proves nothing. Look for the tapped hole pointing outwards. If it doesn't: it is turned round, or bar A and bar B are swapped. Bar B is the one with four square corners.
**If it's wrong:** The tape peels or the socket is too fat for it: wrap it again now, not above the cells.

### 10.2 Cut the four rods and fit their front nuts
*README 0c · 65 min · live: nothing. Do it away from the cells: steel chips short them*

**Why:** the four rods hold the cells pressed together. Too long and a rod hits the LED board, too short and the nylon ring doesn't grip. 324.5 mm leaves about 1.5 mm past the nut at each end.

**Have ready**
- [P19] ×2 M6 rod, 1 m, stainless A4-70 (Forces)
- [M2] ×4 Nylon lock nut M6 (Bolt Depot)
- 2 plain M6 nuts, only as helpers: the spares of the plain M6 nut (Bolt Depot 4776)
- Anti-seize

**Tools:** vise with soft jaws or two pieces of wood, hacksaw with a fine blade, flat file, steel ruler, caliper, two 10 mm spanners, marker, rag.

1. Run one plain nut onto the rod, past the first cut. It cleans the thread when it comes off again.
2. Mark **324.5 mm** from the rod's clean end. <!-- src: README 0c; docs/reviews/2026-12-24-round1-fit.md minor 4 --> Wrap one turn of tape there, so that its edge is the cut line.
3. Clamp the rod between wood close to the line. Bare jaws crush the thread.
4. Saw square to the rod: long, slow strokes with firm pressure. Stainless hardens if the blade only rubs.
5. File the end flat. Then file a bevel all round, at about 45°, down to the bottom of the thread, about 1 mm wide.
6. Brush the thread clean, then unscrew the plain nut over the cut end. It pushes the burr out of the thread.
7. Make four, two from each metre rod. Lay them side by side against a flat face. They must be equally long within 0.5 mm.
8. Wipe the rods clean. Brush a thin film of anti-seize on the last 25 mm at both ends. Keep it off your gloves: it must not get onto copper later.
9. Lock the two plain nuts against each other near the rear end of one rod: hold one with a spanner and turn the other against it.
10. Hold the rod by those two nuts. Drive a **new** nylon lock nut onto the front end, flat face towards the rear, nylon ring towards the rod's end. Stop when **1.5 mm** of rod stands past the nut. <!-- src: README 0c "front tail set to 1.5 mm past its nut" -->
11. Take the two plain nuts off over the rear end. Repeat for all four rods.
12. Mark the front end of each rod with a dot of paint on rod and nut together. The dots show later whether the rod has turned in its nut.

**Check:** four rods, 324.5 mm. A plain nut runs onto every rear end with two fingers. The rod stands 1.5 mm past each front nut, measured with the caliper's depth rod.
**If it's wrong:** A nut won't start: file the bevel again. Put the nut on, turn it backwards until it clicks, then forwards. Still stuck: cut a new rod. Eight uncut rods are left in the box, so this costs half an hour, not a delivery. <!-- src: docs/orders-2026-12-24/other-shops.md section 4, box of 10 -->
**If it's wrong:** A nut gets hot, squeals or jams: stainless is seizing. Stop at once. Add anti-seize, turn back a quarter, then forward slowly. If it stays stuck, throw rod and nut away together. You have two spare nuts and eight spare rods.

### 10.3 Build the stack
*README 0c · 45 min · live: each cell, 3.2 V between its own two studs*

**Second person:** useful for the ten minutes until the front plate stands: holds the rear plate upright. Alone, use the heavy box.

**Why:** a cell that is turned round here becomes a dead short when the bars go on. So each one is metered on its way in.

**Have ready**
- [X7] ×1 G10 floor (SendCutSend)
- [X13] ×9 Mylar spacer (SendCutSend)
- The 8 cells, marked 1 to 8 (from section 5)
- The 2 end plates with their captive nuts; the front one also has its four LED standoffs (from section 9)
- The 4 rods with front nuts (from 10.2)

**Tools:** straight board about 350 mm long, tape, caliper, steel ruler, cardboard, tray for tools.

![Stack open, seen from the near side: floor, rear plate, spacer, cell 1 and so on, front plate, rods going in from the front](fig/10_stack_exploded.png)

1. Clear a flat bench area of 700 × 400 mm. At the front end you need 350 mm of free space to slide the rods in.
2. Sort the floor. The end with two **round** holes is the front; the end with two **long** holes is the rear. <!-- src: tower17.py hold_slots; STL g10_floor hold x -155.37..-143.87 rear, 149.67..154.17 front --> The two foot slots on the near side are 10.7 mm wide, those on the far side 11.2 mm. <!-- src: STL g10_floor, y -63.35..-52.65 and 52.40..63.60 --> Measure them: if the narrow ones are far, turn the floor over.
3. Look at the end plates. Seen from **outside**, the captive nut in the top edge that lies closer to a corner is on your **right**, on both plates. <!-- src: tower17.py so_ys: front y -48, +55; rear -55, +48 --> The plate with the four LED standoffs is the front one, standoffs outwards.
4. Feel the captive nuts at the top and bottom edges. They can stand 0.07 mm proud on the inner face. File a proud corner down now, away from the cells: it would press through the film. <!-- src: README 0c --> Wipe off the filings.
5. Stand the rear plate in the floor: its two feet drop into the two slots at the left end. Have a helper hold it, or lean it against a heavy box.
6. Stand a spacer against the plate's inner face. The spacer's long side is upright.
7. Read cell 1 with the meter: black on the near stud, red on the far stud, **+3.22 V**. Set it against the spacer. Lower it straight; don't drag it over the slots.
8. Spacer, then cell 2, and so on. **Before each cell goes in, read it the same way.** Positions 1, 2, 5, 6 read plus; 3, 4, 7, 8 read minus. Then cover its studs with cardboard.
9. A spacer goes between all cells and at both ends: 9 spacers in all.
10. Stand the front plate against the last spacer, its feet in the front slots.
11. Lay the board along the near side and push all the cells flush against it. The floor must stand out 0.75 mm past the cells on both long sides. <!-- calc: floor 131.8 wide, cells 130.3 (bom.md; docs/cells.md) -->
12. Press each cell down with a flat hand between the studs, not on the vent. No spacer may be caught under a cell.
13. Cover all the studs with cardboard. Slide in the lower two rods from the front, through both plates, between the cells and the plate's edge. Then the upper two.
14. Put a rear nut on each rod by hand, one or two turns, flat face towards the plate. They are counted in 10.4.

**Check:** nine spacers counted at the top edge. The near row reads, from the rear, −, −, +, +, −, −, +, +. A ruler laid over the cell tops shows no cell standing up: no gap over 0.3 mm. ⚠️ (0.3 mm is my own workshop figure)
**If it's wrong:** One cell stands high: a spacer or grit is under it. Take the front plate and the cells down to that one, clean, and put them back.
**If it's wrong:** A rod won't go through: the plates aren't square to each other. Wiggle the front plate. Never hammer a rod past live cells.
**If it's wrong:** One sign is wrong: stop. Take the cells out from the front down to that one and turn it round.

### 10.4 Clamp the stack
*README 0c · 55 min · live: each cell, 3.2 V between its own two studs*

**Why:** the clamp holds the cells still and keeps them from bulging. Too loose and they work against each other, too tight and they can leak: EVE gives both limits. <!-- src: EVE PBRI-LF105-D06-01 rev E section 4.4.2 and Table 16 -->

**Have ready**
- [M2] ×4 Nylon lock nut M6, new, for the rear ends (started by hand in 10.3)

**Tools:** small torque screwdriver (0.1 to 1.2 N·m), large torque screwdriver (1 to 6 N·m), hex-to-square adaptor, 10 mm socket for 1/4 inch drive, 10 mm spanner, caliper, steel ruler of 300 mm or more, permanent marker.

**What you are measuring.** A nylon nut needs torque just to turn, even when it touches nothing. That is the running torque, R. It is different for every nut and can be up to 4.0 N·m when new. <!-- src: docs/maker-rules.md ROD row, Hobson DIN 985 sheet --> Only the torque above R presses on the cells. The clamp needs **1.0 N·m above R**, which gives 3.3 to 5.6 kN on the stack. EVE asks for 3 to 7 kN and allows at most 10 kN. <!-- src: README 0c; docs/maker-rules.md CELL preload row -->

**What the driver feels like.** The torque screwdriver turns the nut smoothly until the set torque is reached. Then it clicks, the handle slips a little, and the nut stands still. "Turns without clicking" means that the setting is above R. Turn slowly and evenly: jerks make it click early.

1. Work from the rear. Hold the front nut of the same rod with the spanner the whole time.
2. Run each rear nut on until a sheet of paper still slides between nut and plate.
3. Set the small driver to **0.8 N·m** and turn the first nut. If it clicks at once, set 1.0, then 1.2. <!-- src: README 0c -->
4. Still clicking at 1.2: change to the large driver. Set 1.4, then 1.6 and so on, in steps of 0.2 N·m.
5. The first setting at which the nut turns steadily through a quarter turn without a click is **R**. Write it down. Back the nut off if it has touched the plate.
6. Repeat for the other three nuts.

*Worked example: the driver clicks at 0.8, 1.0, 1.2, 1.4 and 1.6 N·m with the nut standing still. At 1.8 the nut turns. R = 1.8, so this nut is tightened at 1.8 + 1.0 = 2.8 N·m.*

| Rod, seen from the rear | R (N·m) | R + 1.0 (N·m) | Front tail after (mm) |
|---|---|---|---|
| 1: top left (far side) | | | |
| 2: bottom right (near side) | | | |
| 3: top right (near side) | | | |
| 4: bottom left (far side) | | | |

<!-- from the rear looking forward (+x), left = +y = far side -->

7. Snug all four nuts with your fingers and the spanner until each just touches the plate. Push the cells down and against the board once more.
8. First pass, about half: set each nut's own **R + 0.5 N·m**. Go in the order 1, 2, 3, 4, which is a cross. ⚠️ (the half step is workshop practice; the README asks for two passes)
9. Check that the cells are still flush with the board and flat on the floor. Now is the last easy moment to push one straight.
10. Second pass in the same order at each nut's own **R + 1.0 N·m**, until it clicks. Go round once more at the same setting: no nut may move more than a few degrees.
11. Paint a stripe across nut, rod end and plate on all eight nuts.
12. Measure the distance between the **inner** faces of the end plates, beside the cells, at the height of each rod. Fill in the table: it is the baseline for swelling at every later service. <!-- src: README 0c; docs/structure.md -->

| Inner distance between end plates (mm) | Near side | Far side |
|---|---|---|
| Upper rod | | |
| Lower rod | | |

| | Date | Room (°C) | Mean cell voltage (V) |
|---|---|---|---|
| Baseline taken | | | |

**Check:**
- All four distances are **292.5 mm or more**. <!-- src: README 0c --> Expected: up to 293.7 mm; the clamp may take a few tenths off. <!-- calc: 291.4 + 9 x 0.254 = 293.69 -->
- The four distances agree within what your ruler can show, 0.3 mm. ⚠️ (EVE's own clamp allows 0.1 mm, which a ruler can't prove) <!-- src: docs/module-mounting.md M3 -->
- Rod past the nut: between 1.0 and 1.9 mm at the front, at least 1.0 mm at the rear. The two add up to about 2.9 mm. <!-- calc: 324.5 - 293.7 - 2 x 7.95 - 2 x 6.0 = 2.9; at least 1.0 = one thread pitch, workshop rule -->

**If it's wrong:** R is over 4.0 N·m: that nut is bad. Replace it with a new one. Two spares were bought; a nylon nut that has been off more than once counts as used. <!-- src: README 0c; parts.csv M2 10 bought, 8 needed -->
**If it's wrong:** The front tail gets shorter while you turn the rear nut: the rod is turning in the front nut, and nothing gets tighter. Set the front tail to 1.5 mm again. Then hold the rear nut and drive the front nut instead, with that nut's own R.
**If it's wrong:** The distance is under 292.5 mm: the stack is too short for deck 1's slots. Undo the four nuts, take the rear plate back, and add **2 of the spare spacers** at the rear plate. <!-- src: README 0c --> Use new lock nuts if one has lost its grip, find R again and clamp again.
**If it's wrong:** One corner is wider: loosen all four, push the plate square, start again at 7. Don't pull it straight with one nut.
**If it's wrong:** A cell sits crooked after the clamp: loosen, never hit it.
**Stop if:** a cell bulges, creaks or leaks. Loosen all four nuts evenly and treat it as in step 5.1.

### 10.5 Film over the cell tops
*README 0c · 10 min · live: each cell, 3.2 V between its own two studs*

**Why:** the film keeps the bars off the cell cans, and it lies under every bar. It can't go in later.

**Have ready**
- [X12] ×1 Mylar film over the cell tops (SendCutSend)

**Tools:** tape, scissors.

1. Take off the cardboard and wipe the cell tops with a dry cloth.
2. Lower the film over the studs: 16 round holes over the 16 studs, 8 square windows over the 8 vents. <!-- src: tower17.py mylar_cap; STL -->
3. If the holes don't centre on the studs, turn the film end for end and try again.
4. Tape it to the cans at two corners, clear of the vents.
**Check:** the film lies flat, no vent is covered, no film lies on the metal disc under a stud.
**If it's wrong:** The film catches on a stud's plastic ring: widen that hole with scissors, with the film off the pack. There is only one film: cut a little at a time.
**Stop if:** you are tempted to fit the film later. It lies under every bar and can't go in afterwards.

### 10.6 Deck height, dry
*README 0c and 1 · 70 min · live: each cell, 3.2 V between its own two studs; no series bar is on, so there is no pack voltage*

**Why:** the two pack bars start on the cells and end up on the power bay. The bay's height comes from deck 1, the cells' height from the cells. If the two don't match, the bars pull on the cell studs for ever.

**Have ready**
- [M5] ×4 Standoff M4, 24 mm, steel (DigiKey M2159-4007-S-28)
- [M6] ×12 Shim 4 × 8 × 0.5 mm (McMaster 98055A088)
- [X17] ×1 Pack bar − (SendCutSend)
- [X16] ×1 Pack bar + (SendCutSend)
- [J1] ×1 Flange bolt M8 × 20, serrated (Bolt Depot 17567)
- [J2] ×1 Flange bolt M10 × 20, serrated (Bolt Depot 17572)
- Deck 1 with the finished power bay screwed onto its five standoffs (from section 9)
- The four button head screws M4 × 12 that hold deck 1; they are only borrowed here and counted in section 11
- Within reach: the 22 mm standoffs and the 0.2 mm shims, only if needed

**Tools:** 6 mm spanner or socket, 2.5 mm hex key, isopropyl alcohol, abrasive pad, Kapton tape, straightedge, a strip of paper.

1. Rub the contact faces of both pack bars bright with the abrasive pad, away from the cells. Wipe with isopropyl alcohol. No dust may stay on them.
2. **Pack bar −** is the one with the 8 mm bolt hole in its raised end. Push the M8 flange bolt up through it from below. Cover the head with Kapton. <!-- src: README 1: M8 node A on the -, M10 5191 on the + -->
3. **Pack bar +**: the M10 flange bolt, up from below, Kapton over the head.
4. Put three 0.5 mm shims on the thread of each 24 mm standoff. Screw one into each of the four captive nuts in the top edges of the end plates. Snug with the 6 mm spanner while the nut sits in its pocket. ⚠️ No source gives a torque for this joint; go as far as a short spanner between two fingers takes it.
5. Cover all the studs except the near ones of cells 1 and 2 (cover A and cardboard).
6. Lay pack bar − over the near studs of **cells 1 and 2**, raised end towards you and to the rear. No nuts.
7. Uncover the near studs of **cells 7 and 8**. Lay pack bar + over them, raised end towards the middle of the pack. No nuts.
8. Now take off all the covers. Check that nothing but the two bars lies on the module.
9. With two people, or slowly with both hands, lower deck 1 with the bay straight down. The two raised bar ends come up through the deck's two openings. The M8 bolt goes into the hole of the shunt.
10. Put in the four M4 × 12 screws, finger tight.
11. Look at the − bar. It must lie flat on both cells **and** flat against the shunt's underside at the bolt, without being pushed.
12. Look at the + bar. It must lie flat on both cells, and the top of its raised end must be level with the bay's copper beside it. Test with the straightedge.
<!-- STL: the raised end of bus_pack_neg (top z 252.98) lies UNDER shunt_bar (bottom z 252.98), and the bay plate is open there, so a loose bar can only rest on the cells. README 0c's "bar stands off the bay: add one" reads the wrong way round for a loose bar -->
13. Correct with the shims, **always the same number on all four standoffs**:

| What you see | Do this on all four |
|---|---|
| Bars flat on the cells, but a gap between the − bar and the shunt above it, or the + bar lower than the bay's copper: the deck is **too high** | take one 0.5 mm shim out |
| The shunt rests on the − bar and deck 1 doesn't sit down on all four standoffs, or the + bar stands above the bay's copper: the deck is **too low** | add one 0.5 mm shim |
| Between two 0.5 mm steps | use the 0.2 mm shims |
| All shims out and the deck is still too high | change to the four 22 mm standoffs, start again with three shims |

14. Every change means: screws out, deck 1 lifted straight off, shims changed, deck back on. The bars can only move when the deck is off.
15. When both bars lie flat, slide a strip of paper between a cell stud and the underside of deck 1, from the long side. It must go through over every stud you can reach. Expected gap: about 1.3 mm over a 20 mm stud. <!-- src: tower17.py deck 1 comment, 1.26 mm nominal over a 20.0 mm stud; STL 215.28 - 214.02 -->
16. **Mark where the bars lie.** Stick a strip of Kapton on the film beside each pack bar and draw a line on it along the bar's front end. The + bar must come back to its line within 1 mm: a stop on the bay plate stands 1.1 mm in front of its bolt head, and further forward the bay doesn't sit down. <!-- src: bay17 PL_STOP; worst_gaps17.py -->
17. Write down the result: ______ shims of 0.5 mm, ______ of 0.2 mm, standoff ______ mm.
18. Lift deck 1 off and put it away. Lift both pack bars off, one after the other, the other studs covered. The standoffs and shims stay on the end plates.

**Check:** both bars flat on the cells with no hand on them, deck 1 down on all four standoffs. A 0.2 mm shim doesn't go in between the − bar and the shunt, and the + bar is level with the bay's copper within 0.2 mm. ⚠️ (0.2 mm is the finest shim, not a maker's limit)
**If it's wrong:** A bolt doesn't meet its hole: push the bar on its slots, along the pack. It has about 2.8 mm each way. <!-- STL: pack-bar slots 11.6 long for a 6 mm stud; (11.6 - 6.0) / 2 = 2.8 --> Still off sideways: note how much and in which direction, then stop and ask. Don't open up the shunt: it is never modified.
**If it's wrong:** A stud touches deck 1: add a shim everywhere, and look again at the bars. If both can't be had together, stop and ask.
**If it's wrong:** One bar is right and the other isn't: a bend is out of tolerance. Set the deck for the better compromise, measure the gap that is left, and ask before you pull it shut with a nut.

### 10.7 Gate: before the cells are joined
*README 0c · 20 min · live: each cell, 3.2 V between its own two studs*

**Why:** up to here a mistake costs an hour. A turned cell becomes a dead short with no fuse as soon as bars lie on both ends of its pair. The two pack bars alone close no loop, so quiet pack bars prove nothing. The marks on the tape don't count here, only the meter.

**Have ready**
- The clamped module with its film, all bars off

**Tools:** multimeter, taped probes, pencil.

1. Check the meter itself on one cell: red lead in the V socket, black in COM, about 3.22 V.
2. Black probe on the near stud, red probe on the far stud, positions 1 to 8. Write down the sign too.

| Position | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Must read (V) | +3.22 | +3.22 | −3.22 | −3.22 | +3.22 | +3.22 | −3.22 | −3.22 |
| reading (V) | ____ | ____ | ____ | ____ | ____ | ____ | ____ | ____ |

3. Work out the rest from these eight numbers and fill in the gate table.

| Check | How | Limit | Reading |
|---|---|---|---|
| Direction of all eight | signs in the table above | +, +, −, −, +, +, −, − | reading ____ |
| Spread of all eight | highest minus lowest, signs ignored | 0.020 V | reading ____ |
| Pair 1 and 2 | difference | 0.010 V | reading ____ |
| Pair 3 and 4 | difference | 0.010 V | reading ____ |
| Pair 5 and 6 | difference | 0.010 V | reading ____ |
| Pair 7 and 8 | difference | 0.010 V | reading ____ |
| Lowest cell | from the table above | 2.5 V or more, EVE's lower limit | reading ____ |
| Cells to rear end plate | black on the plate, red on each near stud | no steady voltage: it falls towards 0 V | reading ____ |
| Clamp | the four distances of 10.4 | each 292.5 mm or more | reading ____ |
| Deck height | shims noted in 10.6 | same number on all four standoffs | reading ____ |
| Film | look and feel | lies flat, all eight vents free | reading ____ |
| Loose metal | torch along the cell tops | none | reading ____ |

<!-- src: 0.020 and 0.010 V docs/cells.md section 7 items 2 and 4; 2.5 V docs/cells.md section 3; 292.5 mm README 0c; signs: comment in 5.3 -->

Any box outside its limit: stop, and put it right before any bar touches a stud.

**Check:** twelve boxes filled in, all inside their limits, on the day you fit the bars.
**If it's wrong:** One sign differs: that cell is turned round. Take the film off, open the stack from the front (10.4 backwards), turn the cell, clamp again and repeat 10.4 to 10.7. That takes about two hours. Never "correct" it with a bar.
**If it's wrong:** A pair is over 0.010 V: wait a day and read again. Still over: change its cells as in step 5.3.
**If it's wrong:** A cell shows a steady voltage against the end plate: a can or a stud touches metal. Look for a torn spacer or a chip.
**Stop if:** two cells of a pair have different signs. A bar over them would join them head to tail.

### 10.8 Both pack bars, for good
*README 1 · 35 min · live: each pair of cells, 3.2 V; the pairs are not joined yet, so there is no pack voltage*

**Second person:** in the room from here to the end of 10.10, because a short here can burn your hands or start a fire, and someone has to be able to help and to call. ⚠️ This is my judgement, not a maker's rule.

**Why:** these are the two poles of the pack. They go on first, for two reasons. The voltage between them only appears with the very last series bar, so it is there for the shortest time. And they fill the near studs of cells 1, 2, 7 and 8, so that bar B, the last one, fits in one place only. <!-- src: bp/oneway/bars.py 24 Dec; ops 1745 point 1 -->

**Have ready**
- Pack bar − and pack bar + with their bolts (from 10.6)
- [J11] ×4 Flat washer M6 (Bolt Depot 4516)
- [M1] ×4 Split washer M6 (Bolt Depot 4813)
- The last 4 M6 nuts that came with the cells

**Tools:** large torque screwdriver, adaptors, **deep** 10 mm socket (the nut sits up to 14 mm down its stud), taped; multimeter; permanent marker; Kapton tape. Use the torque screwdriver here, not the long torque wrench: a 250 mm steel handle swinging over live studs is the accident you want to avoid. <!-- torque: README 0c 4 N·m; docs/torque.md row 1 names T3; wrench 10 in long: other-shops.md section 7 -->

1. Look at both flange bolts: threads up, Kapton whole over the heads.
2. Wrap the raised end and the bolt of **both** bars in cardboard or film and tape. Only the flat part with the two cell holes stays bare. The bars can then no longer touch each other or a plate.
3. Cover everything except the near studs of cells 1 and 2. Test: stud 1 against stud 2, **under 0.010 V**.
4. **Right way round:** the bar with the 8 mm bolt goes to the rear. Lay pack bar −, raised end towards you and to the rear. Flat washer, split washer, nut, by hand.
5. Move the bar to its line from the dry fit, square to the pack. **4.0 N·m**, stripe. <!-- src: README 1 -->
6. Cover it. Open only the near studs of cells 7 and 8. Test: stud 7 against stud 8, **under 0.010 V**.
7. **Right way round:** the bar with the 10 mm bolt goes to the front. Lay pack bar +, raised end towards the middle, its front end on the line from the dry fit, within 1 mm. Washers, nuts, **4.0 N·m**, stripe.
8. Cover it. Leave the wraps on the raised ends: they stay on until deck 1 goes on in section 11.

**Check:** black probe on pack bar −, red on pack bar +: **no steady voltage**, the reading drifts towards 0 V. The same from each pack bar to the rear end plate.
**If it's wrong:** A steady voltage of several volts anywhere in this check, one that doesn't fall when you hold the probes for 10 s: something bridges two parts, a chip or a damaged film. Don't go on. Look at the ends of the bars, the standoffs and the film edges with a torch.

### 10.9 The three series bars, bar B last
*README 0c · 60 min · live: 6.4 V after the first two bars; 12.9 V from bar B on, no fuse, for the rest of the pack's life. Don't break off in the middle*

**Why:** the three bars join the four pairs in series. The two A bars each make a half of 6.4 V, and the halves have nothing to do with each other. Bar B joins them, and only then does the pack have its 12.9 V. So everything can be measured before the bar that matters.

**Have ready**
- [X14] ×2 Series bar A, **one corner cut off**, tapped and clean (from section 9)
- [X15] ×1 Series bar B, **four square corners**, tapped and clean (from section 9)
- [J11] ×12 Flat washer M6 (Bolt Depot 4516)
- [M1] ×12 Split washer M6 (Bolt Depot 4813)
- 12 of the 16 M6 nuts that came with the cells
- Cover A, cover B, cardboard

**Tools:** as in 10.8; isopropyl alcohol, abrasive pad.

![Seen from above: the three series bars, their round holes, cut corners and tapped holes, and the five meter points](fig/10_series_bars.png)

**How to tell every bar's direction.** Each bar has one round hole, three long holes and one small tapped hole. The small tapped hole always lies on the edge that faces the **middle of the pack**, towards the row of vents. That holds for all three bars. <!-- src: STLs, 24 Dec: bus_A tap y 26.0 in a bar y 21 to 46; bus_B tap y -26.0 in a bar y -46 to -21; bus_C as A. README 0c says bus_B's tap "toward -y": that is true of the pack's half, not of the bar's edge; a tap on the outer edge would miss flex ring T3 (y -26) by 15 mm -->

| Order | Bar | Lies over | Round hole over | Cut corner | Then you read |
|---|---|---|---|---|---|
| 1st | bar A | **far** studs of cells 1, 2, 3, 4 | cell 1 | rear end, far edge | 6.44 V |
| 2nd | bar A, **turned over end for end** | **far** studs of cells 5, 6, 7, 8 | cell 8 | front end, far edge | 6.44 V |
| 3rd | bar B | **near** studs of cells 3, 4, 5, 6, the only free ones | cell 3 | none | 12.88 V |

<!-- src: README 0c; STL hole match, comment in 5.3 -->

1. Rub the underside of each bar bright and wipe it with isopropyl alcohol, away from the pack. Wipe the discs under the studs. The joint stays **dry**: no paste, no grease, no anti-seize. <!-- current design: README 0c names none for the cell faces; Ox-Gard only at the Z-strap foot, README 15 --> No file or abrasive over the module: chips short it.
2. **First bar.** Cover the whole near row, pack bars too, with cover A and cardboard. Only the far studs of cells 1 to 4 are open.
3. Test before the bar goes on. Black probe on the **far** stud of cell 1, red probe on its near stud: −3.22 V. The same on cell 3: **+3.22 V**. Cells 2 and 4 read like 1 and 3. Lift the cover's edge for the near stud and put it back.
4. **Right way round:** round hole over cell 1, cut corner at the rear on the far edge, tapped hole towards the vents. Hold the bar by its edges, level, above the four studs. Lower it straight down. It must drop on without force and lie flat on all four discs.
5. On each stud: flat washer, split washer, nut. In that order. By hand until it touches. <!-- src: README 0c, flat washer under the split one because of the 9.6 mm slot -->
6. Push the bar to the middle of its play. The round hole lets it move 0.3 mm each way. The flex needs that room later. <!-- src: README 0c -->
7. Hold the bar with one finger in a dry glove. Tighten all four nuts with the torque screwdriver: first to 2 N·m, then to **4.0 N·m** until it clicks. Never over 6 N·m: that is EVE's limit for the terminal. <!-- src: README 0c; docs/torque.md row 1. The 2 N·m first pass is workshop practice --> Paint a stripe on each nut.
8. Look at the end of each stud: at least level with the top of the nut. Expected: 7 to 9 mm past it. <!-- src: README 0c; calc: stud 19 to 20 - bar 3.175 - washers 1.6 + 1.6 - nut about 5 = 7.6 to 8.6 -->
9. Read the voltages of the table below for the first bar. Then cover the bar with cover B.
10. **Second bar.** Open only the far studs of cells 5 to 8. Test: far stud of cell 5 against far stud of cell 6: **under 0.010 V**. Then black on the far stud, red on the near stud of cell 7: +3.22 V. The same on cell 8. Lift the cover's edge for the near stud and put it back.
11. Turn the second bar A over like a page, left end to right. The cut corner is then at the front, on the far edge, and the tapped hole still faces the vents. Lay it, washers, nuts, centre it, **4.0 N·m**, stripe, as in 4 to 8. Read.
12. If the second bar has no room, the first one sits one cell too far forward: stop and take the first one off.
13. Cover the whole far row with cover B. Open only the near studs of cells 3 to 6.
14. **Gate before bar B.** Fill in the four rows marked "before B". The last two are the important ones: a steady voltage there means that the two halves already touch somewhere, and bar B would close a short of 12.9 V. In that case don't lay bar B.
15. **Third bar, bar B. Right way round:** round hole over cell 3, tapped hole towards the vents. Lay it, washers, nuts, centre it, **4.0 N·m**, stripe, as in 4 to 8. Read. Cover everything.

| When | Black probe on | Red probe on | Expected (V) | Limits (V) | You read (V) |
|---|---|---|---|---|---|
| 1st bar on | near stud 1 | near stud 3 | 6.44 | 6.40 to 6.50 | |
| 1st bar on | near stud 2 | near stud 4 | 6.44 | 6.40 to 6.50 | |
| 2nd bar on | near stud 5 | near stud 7 | 6.44 | 6.40 to 6.50 | |
| 2nd bar on | near stud 6 | near stud 8 | 6.44 | 6.40 to 6.50 | |
| before B | near stud 3 | near stud 4 | 0 | under 0.010 | |
| before B | near stud 5 | near stud 6 | 0 | under 0.010 | |
| before B | near stud 3 | near stud 5 | drifts towards 0 | no steady voltage | |
| before B | pack bar − | pack bar + | drifts towards 0 | no steady voltage | |
| bar B on | near stud 1 | near stud 7 | 12.88 | 12.80 to 13.00 | |
| bar B on | near stud 2 | near stud 8 | 12.88 | 12.80 to 13.00 | |

<!-- expected = 2 and 4 x 3.22 V. Limits are my rounding for cells between 3.20 and 3.25 V, not a design figure -->

*If your cells read something other than 3.22 V, expect 2 and 4 times your own mean.*

**Check:** all ten rows in range; twelve stripes; black on the rear end plate, red on pack bar +: the reading drifts down towards 0 V, because the plate is connected to nothing; no bar rocks when you press an end with a dry glove.
**If it's wrong:** A stud doesn't enter its slot: don't force or bend the bar. There is no spare bar. Mark the side that catches, take the bar at least 2 m away from the pack, open the slot by a few tenths with the 1/4 inch round file, take off the burr, wipe it clean, try again. <!-- src: README "Busbar slots" -->
**If it's wrong:** A nut won't start: lift it off and turn it backwards until it drops in. Never put a socket on a nut that hasn't run two full turns by hand.
**If it's wrong:** A stud ends below the top of its nut: stop. A washer is doubled or the bar isn't lying down. <!-- src: README 0c -->
**If it's wrong:** A reading is about 3.2 V or 6.4 V too low, or 0 V: a cell is turned round or a bar lies on the wrong studs. Cover everything, take the last bar off again, last nut first, and meter the cells one by one.
**If it's wrong:** The reading jumps when you press on the bar: a nut or a face isn't seated. Take that bar off, clean it, fit it again.
**Stop if:** it sparks when a bar touches its last studs. Lift the bar straight off. A small tick between two cells of a pair is all that is allowed; a flash means a cell is the wrong way round or something bridges the two halves. Go back to the gate, 10.7.

### 10.10 The sense flex
*README 1 · 50 min · live: 12.9 V on the bars; from the first screw on also the flex*

**Why:** the control board measures every pair, and balances it, through these five screws. The ring's copper is on top, and a thin stiff plate lies underneath. The current passes through the screw's head and thread into the bar. So the screw is the contact: clean, dry, bare head on the ring, no washer, no threadlocker. <!-- src: docs/torque.md row 2; lanes/pcb/flex/design.md, stiffeners on the bottom side -->

**Have ready**
- The flex with its five thermistors soldered on (from section 7)
- [D10] ×5 Button head M3 × 5 (Bolt Depot 18787)

**Tools:** small torque screwdriver, 2 mm hex bit, Kapton tape, scissors, multimeter, torch.

![Flex on the bars from above, five screws T1 to T5 numbered with their bars, tail leaving at the rear](fig/10_flex_taps.png)

1. Tape the torque screwdriver's bare metal nose and the bit. Only the last 3 mm of the bit stays bare. The maker says that this driver isn't meant for live parts. The tape and one open screw at a time are what makes it acceptable here. <!-- src: other-shops.md section 2, driver manual; README 1 -->
2. **Before the flex touches the pack:** wrap Kapton over the bare gold fingers at the end of its tail, both faces. It stays on until the flex is plugged in, in section 12. <!-- src: README 1, "stays on until 15-J1" -->
3. Lay Kapton over the rear end of the first series bar: over its near edge and the rear end of its top. The flex tail crosses there. Keep the tapped hole free. <!-- src: lanes/pcb/flex/hand/README.md: over bus_A's -x end and its y 21 edge -->
4. Uncover the bars, but leave the pack bars' raised ends wrapped. Lay the flex on: **printed side with the TH marks up**, tail to the rear. Don't crease the tail.
5. Find the five rings by their print:

| Ring | Print | Sits on | Side | Against pack bar − (V) |
|---|---|---|---|---|
| T1 | CELL0 PACK- | pack bar −, beside cells 1 and 2 | near | 0.00 |
| T2 | CELL1 | first series bar, between cells 2 and 3 | far | 3.22 |
| T3 | CELL2 | bar B, between cells 4 and 5 | near | 6.44 |
| T4 | CELL3 | second series bar, between cells 6 and 7 | far | 9.66 |
| T5 | CELL4 PACK+ | pack bar +, beside cells 7 and 8 | near | 12.88 |

<!-- src: flex/design.md labels and tap table; STL screws_tap: T1 (-108.9, -26), T2 (-72.2, 26), T3 (1.4, -26), T4 (75.0, 26), T5 (111.7, -31) -->

6. Look straight down through every ring with the torch. You must see the tapped hole, whole, in all five. The room is about 0.2 mm to each side. <!-- src: docs/reviews/2026-12-24-build-reader.md MAJOR 8: ring hole 3.4 mm on an M3 screw -->
7. Start T3 by hand, two turns. Then T2, T4, T1, T5. No screw is tightened yet.
8. Set the driver to **0.55 N·m**, no more. The ring's limit is 0.6 N·m and the driver may be 6 % off. <!-- src: README 1; docs/torque.md row 2 -->
9. Cover all bars but one. Tighten T3 to **0.55 N·m**. Move the cover, then T2, T4, T1, T5.
10. Prove each contact. Beside each ring, by the word CUT, lie two small empty pads. Black probe on pack bar −, red probe with its shaft taped on the pad that is farther from the ring. Compare with the last column of the table. Touch one pad only: slipping onto the ring does no harm, slipping onto another bar does.
11. Leave those empty pads empty, and don't scrape the thin track beside them: it is the fuse. <!-- src: flex/hand/README.md -->
12. Roll the tail loosely, wider than a coffee cup, and tape it to the rear end plate's top so that it doesn't hang.
13. Cover the whole module: covers A and B, then cardboard, then an upturned plastic or cardboard box. Write on it: **"LIVE, 13 V, no fuse. Don't lift."** Now leave it alone for **24 hours**. Date and time: ______.

**Check:** five readings as in the table, each within 0.05 V of the bar it sits on. Every ring lies flat; no screw head stands on the edge of a ring.
**If it's wrong:** One ring is off its hole: don't pull the flex over. Cover the rest, loosen the nuts of **that one bar**, shift the bar until ring and hole line up, then **4.0 N·m** again. If the bar has no play left, stop: note which ring, which direction and how many tenths. <!-- src: README 1 -->
**If it's wrong:** A pad reads 0 V or drifts, while the bar under it reads right: the screw isn't making contact or the thin fuse track is open. Take the screw out, wipe ring and head with isopropyl alcohol, tighten it again with a new screw. Three spare screws were bought. Still nothing: the flex must come off and be repaired or replaced. ⚠️ How many flexes will arrive isn't recorded in the parts list.
**If it's wrong:** A screw turns without getting tight: the thread in the copper is stripped. Don't drill or tap on the live module. That bar comes off (covers on, last bar first). There is no spare bar in the order, so a stripped thread means ordering a new one ⚠️ delivery time not on record. That is why 0.55 N·m is a limit, not a target to beat.
**Stop if:** the Kapton on the tail's fingers is loose or torn. Hold the tail well away from all metal and tape it again before anything else.

### 10.11 After 24 hours: tighten everything again
*README 0c and 1 · 25 min · live: 12.9 V on the bars and the flex*

**Why:** copper, washers and the flex's plastic settle under load, and a nut that has settled is a hot joint later. Deck 1 will cover all of this, so it is the last chance.

**Have ready**
- Nothing new

**Tools:** both torque screwdrivers, taped; deep 10 mm socket, taped; 2 mm bit; multimeter; permanent marker in a second colour if you have one.

1. Read the four groups and the total before you touch anything. Compare with yesterday.

| Black probe on | Red probe on | Expected (V) | Yesterday | Today |
|---|---|---|---|---|
| pack bar − | first series bar | 3.22 | | |
| first series bar | bar B | 3.22 | | |
| bar B | third series bar | 3.22 | | |
| third series bar | pack bar + | 3.22 | | |
| pack bar − | pack bar + | 12.88 | | |

2. Uncover one bar. Set **4.0 N·m** and turn each of its nuts until it clicks. A few degrees of movement are normal. Paint a second stripe. Cover the bar, take the next. 16 nuts in all.
3. The five flex screws: **0.55 N·m** again, one bar open at a time. <!-- src: README 1; docs/torque.md row 2 -->
4. Check that the stripes on the eight rod nuts are unbroken. Don't tighten them: at rest their torque says nothing about the clamp.
5. Measure the four inner distances of 10.4 again and write them beside the first ones.

**Check:** 16 second stripes; every group within 0.010 V of the others, like yesterday ⚠️ (our own figure); the inner distances unchanged within 0.3 mm.
**If it's wrong:** One group has fallen by more than 0.005 V against the others: something is drawing current, or a cell is weak. Look for a bridge on that group first. Nothing is connected that may draw current yet. ⚠️ (0.005 V is a workshop figure)
**If it's wrong:** A nut turns more than a quarter turn before it clicks: wait another 24 h and check that nut a third time.
**Stop if:** a nut never clicks and keeps turning. Its thread or the stud's weld is failing. Take that bar off and look; don't hide it with a new nut.

### 10.12 Gate: before the module goes into the shell
*README 1, preparation only · 25 min · live: 12.9 V on the bars and the flex*

**Why:** in the shell you can't reach the rod nuts, and under deck 1 you can't reach the cell nuts, the bars or the flex screws. Everything found later means lifting out 22 kg of live module again.

**Second person:** book one for section 11, first two steps. The module weighs about 22 kg and is live. <!-- src: README 1, about 22 kg -->

**Have ready**
- For section 11, not used up yet: the four button head screws M4 × 20, the Loctite 243, the 2.5 mm hex key, two lifting straps

**Tools:** multimeter, torch, caliper, 2.5 mm hex key.

1. Try one M4 × 20 screw in a spare thin M4 nut. It must run in by hand.
2. Lift one edge of the cover at a time and fill in the table.

| Check | How | Limit | Reading |
|---|---|---|---|
| Whole pack | black on pack bar −, red on pack bar + | 12.80 to 13.00 V | reading ____ |
| Pair 1 and 2 | pack bar − to first series bar | 3.20 to 3.25 V | reading ____ |
| Pair 3 and 4 | first series bar to bar B | 3.20 to 3.25 V | reading ____ |
| Pair 5 and 6 | bar B to third series bar | 3.20 to 3.25 V | reading ____ |
| Pair 7 and 8 | third series bar to pack bar + | 3.20 to 3.25 V | reading ____ |
| Spread of the four pairs | highest minus lowest | 0.010 V, as in 10.11 | reading ____ |
| Pack bar + to the end plates | red on pack bar +, black on the rear plate, then on the front plate | no steady voltage | rear ____ front ____ |
| Pack bar − to the end plates | red on pack bar −, black on the rear plate, then on the front plate | no steady voltage | rear ____ front ____ |
| Cell nuts | count second stripes | 16 | reading ____ |
| Flex screws | tightened twice, ticked in 10.11 | 5 | reading ____ |
| Rod nuts | stripes unbroken | 8 | reading ____ |
| End-plate distances | four places, as in 10.4 | within 0.3 mm of the first ones | reading ____ |
| 24 h wait | time between 10.10 and 10.11 | 24 h or more | reading ____ |
| Flex tail | Kapton over both faces of the fingers | no gold showing | reading ____ |
| Raised bar ends | wraps and Kapton on both bolts | no copper showing | reading ____ |
| Hold-down nuts, bottom edges | look in from both ends | 4, each in its pocket | reading ____ |
| Deck standoffs and LED standoffs | count; same shims under each | 4 and 4 | reading ____ |
| Loose parts | torch along the cell tops from both ends | none | reading ____ |

<!-- voltage limits: my rounding for cells between 3.20 and 3.25 V, not a design figure ⚠️; the rest as in the steps named -->

A reading to an end plate that starts at some volts and sinks while you hold the probes is a ghost reading: the meter is discharging the plate. That is fine. One that stays put isn't: something bare touches the plate.

The 0.010 V between the four pairs is our own figure ⚠️, borrowed from the limit for the two cells of one pair. <!-- docs/cells.md section 7 item 4 gives 10 mV only within a pair; no source gives one between pairs -->

Any box outside its limit: stop, and put it right here on the bench.

3. Plan the lift: two people, or straps under both end plates. **Never lift by the bars, the rods or the standoffs.** <!-- src: README 1 -->
4. If section 11 doesn't follow today, cover the module as in 10.10, leave the sign on it, and read the voltages again on the day.

**Check:** every box filled in, all inside their limits, and nothing rattles when you tap the end plates with a knuckle.
**If it's wrong:** A hold-down nut has fallen out of its pocket: slide it back in from the side with a wooden stick and hold it with a small strip of Kapton that leaves the hole open.
**If it's wrong:** A pair is outside its window but all four agree within 0.010 V: your cells simply sit a little higher or lower. Compare with the gate 10.7. Lower than there by more than 0.005 V in one pair only: look for a bridge on that pair.
