# 5. Cells

At the end of this section the eight cells are checked, numbered, metered and marked, and stand in the order in which they go into the stack. Nothing has to be finished before it; section 10 can't start without it. Allow 125 minutes. You can stop after any step, as long as every cell is back in its box with its studs covered.

**The words used here and in section 10.** Put the module in front of you with its **rear** end at your left and its **front** end at your right (the front is the end with the LED board). The long side next to you is the **near side**, the other one is the **far side**. Section 11 calls the near side the **strip side (−y)** and the far side the **converter side (+y)**. Position 1 is the rearmost cell, position 8 the front one. <!-- CAD: +x = front, near = -y, far = +y (cad/tower17.py header; a viewer with +x to the right and z up looks along +y) -->

**What can hurt you.** A single cell is only about 3.2 V, which you can't feel, but it can push thousands of amperes through a tool laid across its two studs. <!-- calc: 3.22 V / 0.32 mohm AC resistance (docs/cells.md section 3) = 10 kA, cell alone --> The tool welds itself on or sprays metal. Rings, watch and bracelets off. Safety glasses on. No loose metal on the table.

### 5.1 Unpack and inspect
*README 0c, cell inspection · 40 min · live: each cell, 3.2 V between its own two studs*

**Why:** a damaged cell is easy to swap on the table and very hard to get out of a finished pack.

**Have ready**
- The 8 cells in their boxes
- 8 paper labels, a marker, a phone for photos, the log table from step 5.2

**Tools:** safety glasses, nitrile gloves, caliper, wooden or plastic-topped table, one of the M6 nuts that came with the cells.

1. Clear the table. Lay down cardboard or the foam from the box.
2. Lift out one cell with both hands around its blue body. It weighs about 2 kg. <!-- src: docs/cells.md section 3, 1.98 kg --> Never lift it by the studs.
3. Stand it upright. Never upside down: the vent is the round disc between the two studs, and it must face up. <!-- src: docs/cells.md "Cell orientation" -->
4. Look at the blue film on all six sides. Good: no cut, no bare metal, no bulge, no wetness, no crust round the vent or the studs.
5. Lay the edge of a steel ruler across each large face, well below the studs. A small gap at the edges means the face bulges.
6. Look at the two studs. Good: upright, thread clean, the disc under the stud flat and free of weld spatter. The bar has to lie on that disc.
7. Run the M6 nut down each stud with your fingers, then take it off again. It must reach the bottom without a tool. <!-- src: docs/cells.md section 7 item 3 -->
8. Measure the length of each stud above the disc it stands on. Yours measured 19 to 20 mm. <!-- src: cad/tower17.py DOCAN_STUD comment, measured 23 Dec --> Write down the longest: deck 1 passes close above it.
9. Photograph the label, the top and the QR code. Write the date code in the log.
10. Stick a paper label on the cell's narrow side: C00 to C07. If your own numbers from the caliper photos are still on the cells, keep those. If they aren't, number them in any order now; step 5.3 sorts them by thickness, not by name.
11. Put the cell aside, studs covered with a piece of cardboard. Take the next one.

**Check:** eight labelled cells, eight photos of a QR code, and one date code or batch for all eight. <!-- src: docs/cells.md section 7 item 1 -->
**If it's wrong:** A nut won't start or binds: look for a burr or weld spatter on the first thread. Turn the nut backwards until it drops into the thread, then forwards. Still stuck: clean the first turns with an M6 die. ⚠️ Check that the tap and die set has one. Turn it by hand, let it touch only that one stud, and wipe up every chip. Don't force the nut: the stud is welded on and can't be replaced.
**If it's wrong:** The film has a small cut: cover it with two layers of Kapton. If bare aluminium shows on a large face, don't use the cell until you have asked: the can isn't neutral.
**Stop if:** a cell is swollen, wet, smells sweet or like solvent, is warm, or its vent disc is raised or open. Gloves on, window open. Carry it outside, onto concrete or into a metal bucket with dry sand, away from anything that burns. Don't meter it again, don't tape over the vent. Liquid on skin or clothes: wash at once with running water. In the eyes or mouth: rinse with plenty of water and get medical help at once. <!-- src: EVE rev E, safety instructions, leakage --> There is no ninth cell, so the build stops there until a replacement arrives. ⚠️ How long that takes isn't known.

### 5.2 Meter every cell and fill in the log
*README 0c · 35 min · live: each cell, 3.2 V between its own two studs*

**Why:** two cells joined side by side level out through the bar with nothing to limit the current except their own resistance. Close voltages keep that small. A cell that drops while it stands loses charge inside.

**Have ready**
- The 8 labelled cells
- Red tape or a red marker

**Tools:** multimeter on DC volts with at least three decimals (3.220), caliper, safety glasses.

1. Let the cells stand in the same room for a few hours first, so that they are at the same temperature.
2. Set the meter to DC volts. Red lead in the V socket, black lead in COM. **Check that the red lead isn't in the 10 A socket:** there the meter is a dead short.
3. Touch the black probe to one stud and the red probe to the other. One hand per probe, no tool near.
4. The reading is positive: the stud under the **red** probe is +. The reading has a minus sign: the stud under the **black** probe is +.
5. Put a ring of red tape on the blue film beside the + stud. Write a large + on it. Don't go by the colour of the plastic ring round the stud. <!-- photos of 21 Dec show one light and one black ring; no source in the project says which is + -->
6. Swap the probes and read again. The number must be the same with the other sign.
7. Write the reading in the table with all its digits.
8. Close the caliper and note what it reads: its zero. Then measure the thickness near the bottom edge, film on, without squeezing. Take the reading to 0.05 mm.
9. Repeat for all eight in one go, same meter, same range.

| Cell | Thickness on 23 Dec (mm) | Your thickness (mm) | Voltage on 23 Dec (V) | Voltage today (V) | + marked | Date code |
|---|---|---|---|---|---|---|
| C00 | 36.30 ⚠️ photo blurred, ±0.10 | | 3.22 | | | |
| C01 | 36.35 | | 3.22 | | | |
| C02 | 36.30 | | 3.22 | | | |
| C03 | 36.40 | | 3.22 | | | |
| C04 | 36.40 | | 3.22 | | | |
| C05 | 36.55 | | 3.22 | | | |
| C06 | 36.55 | | 3.22 | | | |
| C07 | 36.55 | | 3.22 | | | |

<!-- table src: docs/cells.md "Our eight cells, measured 23 Dec 2026" -->

**Check:** all eight readings within **0.020 V** of each other; expected about 3.22 V. <!-- src: docs/cells.md section 7 item 2 --> Every thickness between 35.85 and 36.85 mm, which is EVE's 36.35 ±0.50 mm. <!-- src: docs/cells.md section 3, EVE PBRI-LF105-D06-01 rev E --> Every cell has exactly one red +.
**If it's wrong:** All eight have moved together by a few millivolts: that is the meter or the temperature. Only the differences count.
**If it's wrong:** One reads 0.00 V: the probe isn't on metal, or the lead is in the wrong socket. Try a cell you have already read.
**If it's wrong:** One cell is more than 0.020 V below the others: it stays out. Wait a week and measure it again. <!-- src: docs/cells.md section 7 item 2 --> If it has dropped further against the others, it loses charge by itself: don't build it in.
**Stop if:** a cell reads under 2.5 V, EVE's lower limit. <!-- src: docs/cells.md section 3, 2.5 to 3.65 V --> Don't charge it back up.

### 5.3 Choose the order in the stack and the pairs
*README 0c · 15 min · live: nothing new; don't touch the studs*

**Why:** two rules set the order. The **thinnest cells go to the two ends**, because the sense flex has fixed holes and this order leaves it the most room: it can take 0.10 mm of shrinkage per cell under the clamp, against 0.00 mm for cells in number order. <!-- src: lanes/pcb/flex/stack_check.py run 24 Dec: best order tolerates 0.105, number order 0.0, worst -0.04 --> And the **two cells of a pair must be within 0.010 V** of each other, because the first bar connects them directly. <!-- src: docs/cells.md section 7 item 4 -->

**Have ready**
- The filled-in table from step 5.2

**Tools:** pencil.

1. Copy this order. It is the best of all orders for your measured thicknesses.

| Position, from the rear | Cell | Thickness (mm) | Group (parallel pair) | + stud on the | − stud on the |
|---|---|---|---|---|---|
| **1** (rear end) | C00 | 36.30 | 1, the pack's − end | far side | near side |
| **2** | C05 | 36.55 | 1 | far side | near side |
| **3** | C01 | 36.35 | 2 | near side | far side |
| **4** | C06 | 36.55 | 2 | near side | far side |
| **5** | C03 | 36.40 | 3 | far side | near side |
| **6** | C07 | 36.55 | 3 | far side | near side |
| **7** | C04 | 36.40 | 4, the pack's + end | near side | far side |
| **8** (front end) | C02 | 36.30 | 4 | near side | far side |

<!-- Order: stack_check.py "best" = 36.30, 36.55, 36.35, 36.55, 36.40, 36.55, 36.40, 36.30; list index 0 is the T1 / CELL0 / pack- end = rear (T1 at x -108.94, bus_pack_neg STL).
ORIENTATION, PROOF 1 (geometry, 24 Dec): the hole outlines were taken from the STLs in cad/out_tower17/stl and matched to the 16 stud positions. bus_pack_neg: near studs of 1, 2. bus_A: far studs of 1, 2, 3, 4. bus_B: near studs of 3, 4, 5, 6. bus_C (the second bus_A): far studs of 5, 6, 7, 8. bus_pack_pos: near studs of 7, 8. All 16 studs used once. All 256 ways of facing the cells were solved as a circuit with 3.22 V a cell; exactly one has no short and gives +12.88 V at bus_pack_pos: + on the far side for 1, 2, 5, 6 and on the near side for 3, 4, 7, 8.
ORIENTATION, PROOF 2 (independent of the STLs): cad/tower17.py cell_pos_y(k) gives + at +y for k = 0, 1, 4, 5 and at -y for k = 2, 3, 6, 7 (k = position - 1).
CROSS-CHECK 3: flex tap order T1 CELL0 pack- near, T2 CELL1 far, T3 CELL2 near, T4 CELL3 far, T5 CELL4 pack+ near (lanes/pcb/flex/design.md sections 2 and 5) needs the same alternation. -->

2. Check the four pairs with today's voltages: positions 1 and 2, 3 and 4, 5 and 6, 7 and 8. Write each difference down.

| Pair | Cells | Difference (V) | Limit (V) |
|---|---|---|---|
| Group 1 | C00 and C05 | | 0.010 |
| Group 2 | C01 and C06 | | 0.010 |
| Group 3 | C03 and C07 | | 0.010 |
| Group 4 | C04 and C02 | | 0.010 |

3. If a pair is over 0.010 V, swap cells of the same thickness, which costs nothing: C05, C06 and C07 among themselves; C03 with C04; C00 with C02.
4. If your new thicknesses differ from the table, or the cells carried no numbers, use this rule: the two thinnest go to positions 1 and 8, the third thinnest to 3, the next two to 5 and 7, the three thickest to 2, 4 and 6.

**Check:** all four differences at or under 0.010 V, and the sum of the eight thicknesses about 291.4 mm. <!-- src: docs/cells.md "Our eight cells" -->
**If it's wrong:** No swap brings a pair under 0.010 V: let the cells stand another day and measure again. The voltage rule comes before the thickness order. If you have to leave the order in the table, keep the thinnest cells at the ends.
**If it's wrong:** The sum is under 290.2 mm: the stack needs two extra spacers. That is decided in section 10, after clamping. <!-- src: README 0c -->

### 5.4 Mark the cells and stand them in a dry row
*README 0c · 25 min · live: each cell, 3.2 V between its own two studs*

**Why:** one turned cell is a dead short with no fuse. The meter finds it here, where it costs nothing.

**Have ready**
- [CELL] ×8 EVE LF105 cell with welded M6 studs (in hand), sorted

**Tools:** marker, tape, multimeter, cardboard sheet about 300 × 150 mm.

![The row seen from above: rear at the left, + and − of all eight cells, the five bars drawn in outline](fig/05_cell_order.png)

1. Write the position, 1 to 8, on tape on the **top edge of the narrow side** of each cell, on the side that will face you. On positions 1, 2, 5 and 6 that is the − side. On 3, 4, 7 and 8 it is the + side.
2. Tape two labels to the table: REAR at the left, FRONT at the right.
3. **Right way round:** the vent row runs left to right, tops up. Stand cell 1 at the left, large face to the left, + away from you.
4. Stand cell 2 beside it with 20 mm of air between them. + away from you.
5. Cells 3 and 4: + towards you.
6. Cells 5 and 6: + away from you.
7. Cells 7 and 8: + towards you.
8. Look along the row nearest to you. From left to right the marks must read: **−, −, +, +, −, −, +, +**. The far row must read the opposite: **+, +, −, −, +, +, −, −**.
9. Prove it with the meter. Black probe on the near stud, red probe on the far stud of the same cell, one cell after the other.

| Position | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Must read (V), black near, red far | +3.22 | +3.22 | −3.22 | −3.22 | +3.22 | +3.22 | −3.22 | −3.22 |
| You read (V) | | | | | | | | |

**Check:** the eight signs are exactly those of the table. This is the check that prevents a dead short through the bars (bar B at the latest), so do it with the meter, not by looking at the tape.
**If it's wrong:** One sign differs: turn that cell round by half a turn, its top still up. Then check whether its red + is on the wrong stud, and read all eight again.

### 5.5 Store them until section 10
*No README step · 10 min · live: each cell, 3.2 V between its own two studs*

**Why:** the cells arrive partly charged and can't be switched off.

**Have ready**
- The boxes and foam the cells came in

**Tools:** none.

1. Put each cell back upright in its foam, studs up, in the order 1 to 8. Leave the position labels on.
2. Lay cardboard over all the studs. Never put the cells in a metal drawer or under loose hardware.
3. Close the box and write on it: "Live cells. Studs up. Nothing metal on top."
4. Keep the box dry, at room temperature (EVE allows 0 to 35 °C for up to 3 months), <!-- src: EVE rev E Table 2, storage temperature --> off the floor, away from heaters and from anything that burns easily, with a smoke alarm in the room.
5. Don't charge or discharge them. They go into the stack as delivered, at about 3.22 V. <!-- src: README 0c "cells as delivered, 3.22 V"; docs/cells.md section 7 "Left out on purpose" -->

**Check:** on the day you start section 10, read all eight again. Every pair is still within 0.010 V, and no cell has moved more than 0.005 V against the others. ⚠️ (0.005 V is a workshop figure)
**If it's wrong:** One cell has dropped more than the others: treat it as in step 5.2, out for a week and measured again.
