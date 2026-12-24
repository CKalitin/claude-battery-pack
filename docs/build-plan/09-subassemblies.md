## 9. Metalwork and sub-assemblies

At the end of this section the shell stands on two wooden blocks with both plates parked and every earth joint tested, the power bay is a finished module, and both decks carry their converters, deck 2 with the control board. No cell is connected to anything, so nothing here is live except where a step says so. Before you start: the SendCutSend parcel counted (section 4), the earth leads, C10, C12 and C15 made, C15 with the lid's inlet already on it (section 6, 6.26 and 6.28), and the charger set and the inverter checked (section 8). Step 9.22 also needs the finished control board (section 7) and can wait for it. It takes about 10.5 hours of work (an estimate) plus one 24 h wait, and you can stop after any step except 9.10, 9.14 and 9.16.

**Order that saves a day:** do 9.14 to 9.19 first if the contactor and the SB175 parts are there. The bay's 24 h wait then runs while you do the rest. The cell module's dry fit in section 10 needs the finished bay. <!-- src: README v17 step 0c (dry fit), step 5 -->

**Sides, used from here on.** The front is the end with the LED board. Stand behind the pack and look toward the front: the **strip side**, where the power bay goes, is on your right. The **converter side**, with charger and inverter, is on your left. <!-- src: STL g10_bay y -79..7, charger y -17..79; +x front --> Body half A is the strip side. It is the wider one: its half of the floor is 110.75 mm wide. Body half B is the converter side, 62.75 mm. <!-- src: STL body_half_A/B floor y -87..23.75 and 24.25..87 --> "Up" on a loose part means up in the finished pack.

![The pack from behind, with front, rear, the strip side and the converter side named](fig/09-sides.png)

**Torque tools.** Three tools do all the tightening here. <!-- src: docs/hardware-bom.md T1, T3; docs/orders tool list -->

| Tool | Range | Used here for |
|---|---|---|
| Small torque driver (MP014810) | 0.1–1.2 N·m | M3 earth joints, parking screws |
| Large torque driver (MP014811) | 1–6 N·m | front stud nut, charger terminals |
| Torque wrench, ¼ in | 20–200 in-lb | the bay: 72 in-lb is 8.1 N·m, 71 is 8 N·m, 70 is 7.9 N·m |

Both drivers only work clockwise. Undo a joint with a plain key, never with the driver.

### 9.1 Mark the bars and the plates
*README 00 · 10 min · live: nothing*

**Why:** the series bars look alike and the two end plates are identical. A pen mark now removes the doubt later.

**Tools:** paint marker, ruler, the bars and end plates from section 4

1. Find the three series bars: 134.8 × 25 × 3.2 mm copper, each with one round hole, three slots and one tiny hole. <!-- src: scs_dxf/bus_A.dxf, bus_B.dxf -->
2. Two of them have one corner cut off by 4 mm. Those are bars A. The one with four square corners is bar B. <!-- src: README 00; bus_A.dxf -->
3. Write A1, A2 and B near the middle of the long edge that is farthest from the tiny hole. Keep the pen off the holes: ink under a nut is an insulator.
4. Take the two aluminium end plates. Lay each with its feet toward you and the face up that you choose as the outer one: the outer face is the one where the upper nut pocket nearer a side edge (24 mm) is on the right. The other upper pocket is 31 mm from the left edge. <!-- src: STL module_endplates; geometry, 2026-12-24 -->
5. Write OUT on that face of both. Write FRONT on one and REAR on the other.

![Series bars A and B side by side, cut corner and sense hole marked](fig/09-bars.png)

**Check:** two bars with a cut corner, one without. On both end plates the word OUT is readable with the feet down and the 24 mm pocket on the right.
**If it's wrong:** isopropyl takes the marker off.

### 9.2 Tap M3 in the three series bars
*README 00 · 30 min · live: nothing*

**Why:** the sense screw of each bar goes here. SendCutSend can't tap a bar this narrow, so the hole comes drilled to 2.6 mm, the right size for an M3 × 0.5 tap. <!-- src: README 00 --> The two pack bars come tapped.

**Have ready**
- three series bars (from 9.1)
- one M3 × 5 screw as a gauge; it goes back into its bag

**Tools:** M3 tap and handle, vise with soft jaws, cutting fluid, safety glasses, isopropyl, lint-free cloth

1. Glasses on. Clamp the bar flat between the soft jaws with the tiny hole clear of the jaws.
2. Put one drop of cutting fluid on the tap.
3. Start the tap square to the face. Look at it from the front and from the side after the first full turn, while you can still correct it.
4. Turn half a turn in, then a quarter turn back to break the chip. Go on until the tap comes out below the 3.2 mm bar. <!-- src: README 00 -->
5. Wind the tap out. Do the other two bars the same way.
6. Take off the burr on both faces with two light strokes of the abrasive pad.
7. Blow or brush out the chips, then wipe the hole with isopropyl.

**Check:** the M3 screw runs in by hand through the full thickness, and stands square to the bar.
**If it's wrong:** stiff: run the tap through once more. Thread torn: that bar can't hold its sense screw, and there is no spare series bar in the order. A new one from SendCutSend means a new order and its delivery time. Step 9.2a tries the finished threads.
**One-shot parts:** the three bars; each hole can be tapped once.
**Stop if:** the tap squeaks or springs back. Back it out and clean it. A tap broken in copper usually costs the bar. There is one spare tap.

**Before you go on:** sweep and wipe the bench. A copper chip that reaches the cells is a short. <!-- src: README 00 -->

### 9.2a Try the threads in the copper
*README 00, 12 · 20 min · live: nothing*

**Why:** copper is soft and only 3.2 mm thick here. The M4 thread in the − rail gets 1.2 N·m, by our estimate about half of what it holds. <!-- src: docs/torque.md row "− rail ear" --> Nobody has tested it. If it fails now you lose a rail; if it fails in section 11, the joint sits in a live pack.

**What to try it on:** the orders hold no spare copper. So you learn the feel on a spare brass standoff, then load each real thread once, on the bench, to its working torque. A piece of 3.2 mm copper with a 3.3 mm hole tapped M4 would be the better first trial, because you could turn that one until it fails. It is in no order ⚠️.

**Have ready**
- − rail and the three series bars (tapped, from 9.2)
- one spare M3 brass standoff from the LED bag: 5 ordered, 4 needed
- borrowed, back into their bags afterwards: one M3 × 5 screw, one M3 washer, one M4 × 6 screw, one M4 washer, one M4 conical spring washer

**Tools:** small torque driver, 2 mm and 2.5 mm hex bits, 2 mm key, vise with soft jaws, magnifier

1. **Learn the feel.** Clamp the spare standoff in the vise. Run the M3 × 5 screw two turns into its threaded end and put a washer or nut stack under the head, so that only those two turns carry. Tighten with the plain key until the thread fails. Brass is harder than copper, so this shows how failing feels, not at what torque copper fails.
2. A good thread gets stiffer evenly, up to a clear stop. A failing one goes soft: the key turns on and the resistance stays the same or drops. In copper, bright hairs then hang on the screw.
3. Throw that standoff and that screw away.
4. **M3 taps.** Take a new M3 × 5 screw and the M3 washer, which stands in for the flex ring. Set the driver to 0.55 N·m, tighten slowly, stop at the first click: **0.55 N·m**. <!-- src: docs/torque.md flex-tap --> Do all three bars, once each.
5. **M4 thread.** It is in the narrow ear of the − rail, 46.5 mm from the rear edge and 6.5 mm from the strip-side edge. <!-- src: bus_mod_neg DXF --> Put the M4 × 6 screw through the spring washer and then the flat washer, which stands in for the ring. **Right way round:** the hollow side of the spring washer faces the flat washer.
6. Start the screw by hand. Tighten in three stages, slowly: 0.6, then 0.9, then **1.2 N·m**, stopping at each first click. The first two stages are only there to feel the thread. Go to 1.2 once and not again: each tightening wears soft copper a little.
7. Undo every screw with a plain key and look at the threads through the magnifier.

**Check:** each driver clicks while the screw is still getting stiffer. Afterwards the screw runs in again by hand, and no copper hair hangs on it.
**If it's wrong:** stiff from the first turn: a chip or a crossed thread, not a weak one. Back out, clean, start again by hand.
**Stop if:** the screw keeps turning and the driver doesn't click. Don't add a turn to see whether it catches. Mark the part and ask: that thread is gone.
**One-shot parts:** the − rail and the bars. No spare is ordered of either. A new one costs a SendCutSend order and its delivery time.
**What this shows:** that the thread takes its working torque once. It doesn't measure the margin.

### 9.3 Chase the 14 body threads
*README 00 · 25 min · live: nothing*

**Why:** the threads in the shell tabs weren't plugged before painting, so they are full of coat. <!-- src: README 00; docs/torque.md audit 2026-12-03 -->

**Have ready**
- [X1] ×1 Body half A, red
- [X2] ×1 Body half B, red

**Tools:** M4 tap and handle, brush, isopropyl, one M4 screw as a gauge

1. Lay half A on a towel. Find its 8 tapped tabs: at each end three on the wall side and one on the floor near the middle of the pack. <!-- src: README 00 (8 in A); STL body_half_A -->
2. Run the M4 tap through each one by hand, without oil, straight along the old thread. It should cut only paint.
3. Do half B's 6: three at each end. <!-- src: README 00 (6 in B) -->
4. Brush out the dust and wipe the tabs.

**Check:** an M4 screw runs through all 14 with two fingers. Count aloud: 8 and 6.
**If it's wrong:** the tap needs force from the first turn: it is cross-threaded. Take it out, turn it backward until you feel it drop into the thread, then start again.
**Stop if:** a thread turns without ever gripping. The tab is only 1.6 mm thick, about 2.3 turns of thread, <!-- src: docs/torque.md audit 2026-12-03 --> so a stripped one can't be cut again. Mark it and ask before you use that tab.
**One-shot parts:** the tabs. No spare body half is ordered.

### 9.4 Clean the copper
*README 00, 5 · 40 min · live: nothing*

**Why:** the current goes through the faces that touch. A grey or brown skin on them makes heat.

**Have ready**
- all copper parts: three series bars, two pack bars, + rail, − rail, in-bar, Z-strap, and the shunt

**Tools:** abrasive pads, isopropyl, lint-free cloths, clean gloves, zip bags, ¼ in (6.35 mm) round file

1. Rub each contact face with the abrasive pad until it's evenly bright: around every hole and slot, a patch as wide as the bar, on both sides.
2. On the shunt, rub only the copper around its two holes. Keep dust and pad off the small circuit board and off the cable.
3. Wipe with isopropyl until the cloth stays clean, and let it dry.
4. From now on hold the copper by its edges or with clean gloves. Finger marks are the start of the next brown spot.
5. Put each part in its own bag until it's used. If a face has turned brown again before assembly, repeat it.

**Slots that don't fit later:** if a slot misses a stud by a few tenths of a millimetre, open it with the round file, away from the cells, and clean the chips off. Never pull or push a bar onto its studs: that loads the cell terminals sideways. <!-- src: README "Busbar slots" -->

**Joint grease:** only the Z-strap foot gets a thin film, in section 12. <!-- src: README; docs/hardware-bom.md C7; docs/torque.md Z-strap foot --> Everything in this section stays dry.

**Check:** under a lamp, no dark patch within 10 mm of any hole.

### 9.5 Kapton on the bar edges under the flex
*README 1 · 15 min · live: nothing*

**Why:** the flex crosses the bars' sharp edges. Its coating is the only insulation there, so the edge gets a layer of tape.

**Have ready**
- series bars A1, A2 and B (from 9.4)
- Kapton tape, 12.7 mm wide (you have it)

**Tools:** ruler, sharp knife, clean gloves

1. Put bar A1 in front of you with the tiny hole's edge toward you **and the cut end to your left**. That hole is 5 mm from this edge and 67 mm from the cut end. <!-- src: bus_A.dxf hole at 67.05 / 5.0 -->
2. Cut a 21 mm strip. Put its middle on the edge toward you, from 57 to 78 mm from the cut end, and fold it over: 3 mm covers the edge itself, and about 4.7 mm lies on **each** face. Both A bars are then the same, whichever face ends up on top. <!-- src: flex overlap 57.7 to 75.7 mm, geometry check 2026-12-24 -->
3. The strip now reaches the tiny hole on both faces. On **each** face cut out a round of at least 9 mm centred on it and lift it off. The sense ring is 7.6 mm across and must sit on bare copper. <!-- src: flex ring Ø7.6, geometry; pcb layout guidelines -->
4. Tape nowhere else. The strip's corners end about 2 mm short of the cell discs, so don't let it creep further onto the face. <!-- calc 24 Dec: disc dia 18 (tower17 TERM_D, model value) at 49.1 and 85.7 mm from the cut end; tape corner 57 mm, 4.7 mm in: 11.1 - 9 = 2.1 mm --> ⚠️ (the disc size is the model's; look at it on the real cells)
5. Bar A2: exactly the same.
6. On bar B, tape only the edge near its tiny hole, from 57 to 78 mm from the end, and cut out the same round. <!-- src: flex over bus_B at 58 to 76 mm; hole at 67.4 from either end -->

![Bar A with both strips, the bare round at the sense hole, and the washer areas](fig/09-bar-tape.png)

**Check:** nothing sticky inside the 9 mm round on either face, or where a cell disc or a nut's washer will sit.
**If it's wrong:** peel, wipe with isopropyl, start again.

### 9.6 End plates: eight captive nuts
*README 0c · 30 min · live: nothing*

**Why:** four of these nuts hold the module to the floor and four carry deck 1. Once the cells are clamped you can't reach behind them.

**Have ready**
- [X6] ×2 Module end plate, 6061, 8 mm
- [M4] ×8 Thin nut M4 (Bolt Depot)
- Kapton tape

**Tools:** small flat file, tweezers, one M4 × 20 screw as a gauge, isopropyl

1. Lay the plate with OUT up. Find four small windows, 7.3 × 3.1 mm, each with a slot running from it to the plate's edge. Two are at the bottom between the feet, 33 mm from each side edge. Two are at the top, 31 mm and 24 mm from the side edges. <!-- src: STL module_endplates, geometry 2026-12-24 -->
2. Drop a nut into each window. It goes in through the face and stands on edge, its hole in line with the slot.
3. **Right way round:** one pair of the nut's corners points through the plate, toward the two faces. The flats bear on the long sides of the window.
4. Turn the gauge screw into the nut from the plate's edge. It must go in by hand and pull the nut square.
5. Lay a ruler across the window. The nut is 8.08 mm across its corners and the plate 7.95 mm thick, so a corner can stand up to about 0.1 mm proud. <!-- src: ISO 4035 M4 e 8.08 with 7 AF; plate 7.95 geometry --> File any corner that lifts the ruler, with the nut out of the plate.
6. Wipe both faces. With the nuts in, stick a Kapton strip over every window on the inner face, then on the outer face: 4 strips on each face. Don't cover the open slot at the plate's edge.
7. Do the second plate.

**No threadlocker here.** The drop goes on the screws, when the module is bolted down in section 11.

![End plate from its outer face: four pockets, nut direction, tape strips, two LED holes](fig/09-endplate.png)

**Check:** shake the plate: no nut falls out. The gauge screw still starts by hand in all 8 nuts.
**If it's wrong:** nut turned in its pocket: pull one strip, set it right, tape again.
**One-shot parts:** none. The order has 15 nuts for 8 places.

### 9.7 LED standoffs on the front end plate
*README 3 · 10 min · live: nothing*

**Why:** the LED board hangs on these four. With the plate flat on the bench you can run them in straight.

**Have ready**
- [S7] ×4 Standoff M3, 10 mm, brass, male-female (DigiKey)
- end plate marked FRONT (from 9.6)

**Tools:** 5.5 mm spanner, isopropyl

1. Find the four tapped M3 holes, 32.3 mm from each side edge, 25.3 mm and 87.5 mm below the top edge. <!-- src: STL module_endplates, geometry 2026-12-24 -->
2. Run each standoff in by hand, from the OUT face. The 6 mm thread stays inside the plate, which is 7.95 mm thick. <!-- src: hardware-bom S7 (6 mm male); plate 7.95 geometry -->
3. Snug each with the spanner: a light pull with two fingers. No maker's figure is known for this joint ⚠️.

**Check:** a ruler laid across all four ends touches all four. Nothing comes through on the inner face.
**If it's wrong:** it comes through: the thread is longer than 6 mm. Put a washer under the shoulder, and note it, because the LED board then sits farther out. One spare standoff was used up in 9.2a, so there is no other.

The rear plate has the same four holes. They stay empty.

### 9.8 Front plate: two earth rings on the stud
*README 0 · 25 min · live: nothing*

**Why:** this stud carries the earth of the whole case. No torque tool fits its nut once the plate is on the pack, so it's done now, on the bench. <!-- src: README 0 -->

**Have ready**
- [X4] ×1 Front plate, black, hole grid, one M4 stud
- [S19] ×1 Conical spring washer M4 (McMaster)
- [S2] ×1 Thin nut M4, zinc-plated steel (McMaster)
- chassis lead, 400 mm, a ring on both ends; the front one is F1 (from 6.8)
- jumper to half B's front, ring F2, 125 mm lead (from section 6)

**Tools:** large torque driver, ¼ in hex-to-square adaptor, 7 mm deep socket, tape

1. Lay the plate on a towel, inner face up, top edge away from you. The stud is at the top left: 20 mm from the left edge, 67.3 mm below the top edge. <!-- src: plate_front DXF, 2026-12-24 -->
2. Turn the thin nut on and off once by hand.
3. Ring F1 on first, its sleeve pointing right, level with the top edge.
4. Coil the rest of that lead. Its other ring, for the lid, stays wrapped in Kapton. Tape the coil to the plate, away from the stud. It stays there until the lid is fitted. <!-- src: README 0 -->
5. Ring F2 on top, its sleeve pointing down and to the right. Turn it up toward F1 until the two sleeves lie side by side. That gives 46° from straight down; 44–48° is right, so you don't measure. <!-- src: README 0 -->
6. Spring washer on. **Right way round:** it's a shallow cone. The hollow side faces the ring, the raised middle faces the nut.
7. Nut on by hand. Hold F2 still with a finger.
8. **1.6 N·m** with the large driver, then a stripe of paint across nut and stud. <!-- src: docs/torque.md front stud -->

From the plate up, the stack is: plate, F1, F2, spring washer, nut. <!-- src: README 0; docs/fig/pe_bonds.png -->

![Front stud stack seen from the inside, with both sleeve directions and the cone of the washer](fig/09-front-stack.png)

**Check:** at least 2.5 mm of thread stands past the nut <!-- src: README 0, worst case 2.60 --> and neither ring turns when you push its sleeve lightly.
**If it's wrong:** F2 turned with the nut: undo it with a plain spanner and repeat with a new spring washer. There are plenty of both.
**Stop if:** the stud turns in the plate. It is pressed in and can't be repaired; the plate would have to be ordered again.

### 9.9 Side bumpers and the two rear wall joints
*README 0 · 25 min · live: nothing*

**Why:** the bumpers are the module's side stops. The wall screws can only be reached with a torque driver while each half is open.

**Have ready**
- [P20] ×4 Side bumper, black square (McMaster)
- [S14] ×2 Button head M3 x 4 (McMaster, own bag)
- [S15] ×2 Conical spring washer M3 (McMaster)
- two rear jumpers, 120 mm (from section 6)
- both body halves (from 9.3)

**Tools:** small torque driver, 2 mm hex bit, ruler, isopropyl, masking tape

1. Lay half B on its outer wall, inside up. Put it on the two wooden blocks, with a towel between.
2. Mark two bumper centres on the inside of the wall, 129.8 mm below the bend where the wall turns inward at the top: one 23.6 mm from the front edge, one 13.9 mm from the rear edge. <!-- src: README 0 (x ±151.9, z 188); STL, 2026-12-24 -->
3. Wipe both spots with isopropyl, let them dry, press a pad on each for 10 seconds. **Right way round:** sticky side to the wall, the narrower face into the pack. <!-- src: README 0 -->
4. Find the earth nut near the rear: 41.8 mm from the rear edge, 13.8 mm below that same bend. The lid nut beside it is about 3.5 mm higher and only about 31 mm from the edge. **Don't mix them up.** <!-- src: STL body_half_B wall nuts, 2026-12-24 -->
5. Put a spring washer on an M3 × 4 screw, then the jumper's ring. **Right way round:** raised middle toward the screw head, hollow side toward the ring.
6. Start the screw by hand. Turn the sleeve so it points down and toward the rear, at 45° or a little steeper. <!-- src: README 0 -->
7. Hold the sleeve there and tighten: **0.4 N·m**, driver straight in line with the screw. Paint a stripe. <!-- src: docs/torque.md wall bonds -->
8. Do half A: the same two bumpers, and the earth nut near its rear, 45.8 mm from the rear edge. Its sleeve also points down and toward the rear. <!-- src: STL body_half_A, 2026-12-24 -->

![Inside of both walls: earth nuts, lid nuts, bumpers, distances from the edges, sleeve angles](fig/09-walls.png)

**Check:** a light push on the sleeve doesn't turn it. Nothing stands out on the outer face of the wall.
**If it's wrong:** ring at the wrong angle: undo with a plain 2 mm key, turn it, tighten again with the driver.
**Stop if:** the screw turns on and on without the driver clicking. The nut is spinning in the wall: it lets go at 0.9 N·m, <!-- src: docs/torque.md (PEM torque-out 0.9) --> which a plain key passes easily. Put this half aside and ask.
**Screw length:** a screw longer than 4.24 mm pokes into the lid's skirt. <!-- src: stack check, fasteners17 --> Use only the bag marked M3 × 4.
**One-shot parts:** a bumper you peel off doesn't stick again. The pack holds 50 and you need 4. A spring washer pressed flat goes in the bin: 100 for 5 places.

### 9.10 Hang the front plate on half B and join them
*README 0, stand · 25 min · live: nothing*

**Second person:** holds the plate upright until its parking screw is in.

**Why:** the front jumper ties a loose plate to a loose half. Held by one screw first, the plate can't pull on the ring while you tighten the wall end.

**Have ready**
- [BS2] ×1 Round spacer 31.75 mm, aluminium (DigiKey)
- [BS3] ×1 Button head M4 x 40 (Bolt Depot)
- [D5] ×1 Flat washer M4 (Bolt Depot)
- [S14] ×1 Button head M3 x 4 (own bag)
- [S15] ×1 Conical spring washer M3
- front plate (from 9.8), half B (from 9.9)

**Tools:** small torque driver, 2 mm and 2.5 mm hex bits

1. Half B still lies on its outer wall on the blocks, inside up. The blocks matter: the plate reaches 8 mm past the wall. <!-- src: plate 190 wide, shell 174 -->
2. Stand the front plate at the front end, inner face toward the half, top to top.
3. Find the plate's hole 17.2 mm from its converter-side edge and 69.25 mm above its bottom edge. Push the M4 × 40 screw through it from outside, then put the M4 washer and the spacer on it. <!-- src: README stand; plate_front DXF -->
4. Turn the screw into the lowest tab of half B, **1.0 N·m**. The plate now stands 32.55 mm out. <!-- src: README stand; docs/torque.md plate screws -->
5. Bring the free ring of the front jumper to the earth nut near the front of the wall: 43.5 mm from the front edge, 13.8 mm below the bend. <!-- src: STL body_half_B -->
6. Screw, spring washer and ring as in 9.9. **Right way round:** hollow side of the washer toward the ring, the sleeve pointing down and toward the front at 45° or a little steeper. At 40° it stands almost in the way of the end plate. <!-- src: README 0 -->
7. **0.4 N·m**, then a stripe.

From the screw head in, the parking stack is: head, plate, washer, spacer, tab. Don't leave out the washer. The spacer alone rests on the hole's rim by only 0.2 mm. <!-- src: README stand -->

**Check:** the jumper hangs slack. Look at it while you rock the plate a little: it must never go tight.
**If it's wrong:** it goes tight: check that there is exactly one spacer and one washer. There is only 0.2 mm in hand, <!-- src: README stand --> so never park this plate farther out.
**Don't stop here.** One screw holds the plate. Go straight on to 9.11.

### 9.11 Join the shell on the stand and park the plates
*README 0b, stand · 25 min · live: nothing*

**Why:** the plates stand off so the module can come in from above, and the parked plates hold the two halves together until then.

**Have ready**
- [X5] ×1 Rear plate, black, hole grid, two M3 clinch nuts
- [BS2] ×3 Round spacer 31.75 mm, aluminium
- [BS3] ×3 Button head M4 x 40
- [D5] ×3 Flat washer M4
- two 2×4 offcuts, 38 × 89 × 250 mm
- Kapton tape

**Tools:** small torque driver, 2.5 mm hex bit, square

**Second person:** to hold half B with its plate while you bring half A in. Alone: stand half A first, because its floor is wide enough to stand by itself.

1. On the rear plate's inner face, lay one Kapton strip 125 mm long: 26 to 39 mm from the converter-side edge, from 66 to 191 mm below the top edge. It lies behind the flex later. <!-- src: README 1b film strip; tower17 geometry, 2026-12-24 -->
2. Lay the two blocks flat and parallel across the bench. The front one's centre goes 85 mm behind the shell's front edge, the rear one's 76 mm in front of the rear edge. <!-- src: README stand (x ±90); shell x -165.75..175.5 -->
3. Stand half A on the blocks, floor down.
4. Lift half B and the front plate together, one hand under each. Set them down beside half A, floors butted, ends flush.
5. Park the front plate on half A's lowest front tab too: screw, plate, washer, spacer, tab, **1.0 N·m**.
6. Park the rear plate on both lowest rear tabs the same way, inner face toward the shell, both screws **1.0 N·m**.
7. Check that no block covers one of the four hold-down holes in the floor. They must stay open from below. <!-- src: README stand (clear of the holes at x ±155.7) -->

![The shell on its blocks with both plates parked 32.55 mm out](fig/09-parked.png)

**Check:** measure the gap between plate and shell at all four screws: 32 to 33 mm. The floors meet without a step.
**If it's wrong:** one gap is smaller: a spacer or washer is missing. Take only that screw out, with a hand on the plate.
**Don't lean on a parked plate.** Each weighs about 0.5 kg <!-- src: README stand --> and hangs on two thin screws.

### 9.12 Rear plate: three earth rings
*README 0b · 25 min · live: nothing*

**Why:** both halves are earthed only through this plate. The README does this with the plate loose on the bench, but then the two jumpers tie three loose parts together. With the shell empty and open at the top, the driver reaches both nuts from the inside, above the walls.

**Have ready**
- [S15] ×2 Conical spring washer M3
- [S14] ×1 Button head M3 x 4 (own bag)
- [D10] ×1 Button head M3 x 5 (Bolt Depot)
- H2b lead with its rear ring, 140 mm (from section 6, C03)
- free ends of the two rear jumpers (from 9.9)

**Tools:** small torque driver, 2 mm hex bit

1. Hold the driver with its bit inside the shell and check that it has room to stand level with the nuts. They sit 46 mm in from each side edge and 67.3 mm below the plate's top edge. <!-- src: plate_rear DXF -->
2. Strip-side nut: put a spring washer on the M3 × 5 screw. **Right way round:** hollow side toward the rings, raised middle toward the screw head. Then the ring from half A. Then the H2b ring. The H2b ring ends up against the plate. <!-- src: README 0b (H2b first) -->
3. Start the screw by hand. H2b's sleeve points straight at the strip-side wall, level. If it points to the middle, it sits in the fan's way. <!-- src: README 0b -->
4. The half A sleeve points straight down.
5. Hold both and tighten: **0.4 N·m**, then a stripe. <!-- src: docs/torque.md -->
6. Converter-side nut: the M3 × 4 screw, a spring washer the same way round, the ring from half B, sleeve straight down. **0.4 N·m**, then a stripe.
7. Coil the loose end of H2b and tape it to the plate. It is plugged in when the control board goes in.

| Place | From the plate inward |
|---|---|
| Strip side | H2b ring, ring from half A, spring washer, M3 × 5 |
| Converter side | ring from half B, spring washer, M3 × 4 |

![Rear plate from the inside with both stacks and the three sleeve directions](fig/09-rear-stack.png)

**Check:** the jumpers hang slack, and the longer screw is on the strip side, where there are two rings.
**If it's wrong:** lengths swapped: an M3 × 4 on the strip side grips too few turns. Undo both with a plain key and change them.
**Stop if:** a screw turns without the driver clicking: the nut spins in the plate, as in 9.9.

### 9.13 First earth test, 10 A
*README 0b, 16 · 15 min · live: 10 A at about 1 V, harmless to touch*

**Why:** a bad joint is cheap to redo now. Later it is behind the cells.

**Tools:** bench supply that holds 10 A constant (not ordered yet), two leads for 10 A with clips, multimeter, two M3 screws, clock

1. Turn an M3 × 4 screw by hand into one lid nut of each half. These are the test points. <!-- src: README 16 -->
2. Set the supply to 3 V and 10 A as in step 3.5, then switch its output off.
3. Clip its − lead on the front stud's thread, its + lead on half A's test screw.
4. Switch on. The supply must show 10 A. Keep it on for 60 s.
5. Measure volts with the meter's own tips on the stud thread and on the screw, not on the clips.
6. Repeat with the + clip on half B's test screw. Then move the + clip to the converter-side screw on the rear plate, and last to the head of a front parking screw for the front plate, and measure at the same place each time.
7. Write the four values into the test record (section 15).

**Check:** at 10 A, **1.0 V or less** at each point. That is 0.1 Ω. <!-- src: docs/enclosure.md bench bond test --> The limit is ours, not from a standard we have read ⚠️. A good joint reads far lower; expect mostly the wire: a value many times your other ones is a bad joint even if it passes.
**If it's wrong:** half A alone is high: the joints on the rear plate's strip side or half A's wall. Both halves high: the front stud or half B's front wall joint. Undo that joint, clean the ring and the nut's face, use a new spring washer, tighten, test again.
**What this test can't show:** the four parking screws also touch both parts and can carry some of the current. The final earth test in section 12 is the one that counts.

Take the test screws out. Repeat this test after 24 h: painted joints settle, and it shows as a higher reading. The wait is our own rule. There is no second tightening of these joints. <!-- src: docs/torque.md Order -->

### 9.14 Bay: copper, bolts and glue
*README 5 · 40 min · live: nothing*

**Why:** three bolts must not turn or fall out when their nuts are out of reach. Their heads sit in six-sided pockets under the copper, and glue keeps them there.

**Have ready**
- [X11] ×1 Bay plate, G10, 3.2 mm
- [X18] ×1 + rail
- [X19] ×1 − rail
- [X20] ×1 In-bar
- [J3] ×1 Hex bolt M8 x 25 (Bolt Depot)
- [J4] ×1 Hex bolt M6 x 20 (Bolt Depot)
- [J5] ×1 Hex bolt M10 x 25, 16 mm head (McMaster)
- 5-minute epoxy (local store)

**Right way round for all three bars:** compare hole by hole with the plate below. A wrong way round usually leaves a hole covered, **but not on the in-bar:** flipped over, both its holes still line up, and it then bypasses the main fuse. Its long straight edge faces the front of the pack, and the small ear at its strip-side end points toward the contactor's place but clears it. Flipped, the ear lies under the contactor, which then can't sit down flat. <!-- src: bay17 24 Dec; bp/flip2.py: flipped bar overlaps the contactor's barrier by 25 mm2 -->

**Tools:** toothpick, card for mixing, masking tape, isopropyl, two blocks about 40 mm high, caliper

1. Measure the M10 bolt's head: 16 mm across the flats. A 17 mm head won't go into its 16.5 mm pocket. <!-- src: README "Buy ISO 4017"; bay17 pocket 16.5 -->
2. Lay the bay plate as it sits in the pack, front to your right, the strip side toward you. The big missing corner is at the rear, the strip side: near you on the left.
3. Lay the copper on it dry and learn the places:

| Copper | Where on the plate | Bolt, and its place from the plate's rear edge and strip-side edge |
|---|---|---|
| − rail | rear | M8 × 25 at 69.5 / 20 mm, called node B |
| + rail | middle to front, tab toward the converter side | M10 × 25 at 161 / 32 mm |
| In-bar | front, across the plate | M6 × 20 at 296.5 / 70 mm, the Z-strap's foot |
<!-- src: g10_bay DXF and bay17, 2026-12-24 -->

4. Push each bolt up through its pocket and the copper. The head sits in the pocket and presses on the copper, not on the plate.
5. Tape the copper to the plate so nothing shifts. Look at the big holes: the copper's holes must be centred over the plate's holes for the contactor and the two SB175 contacts.
6. Turn the whole thing over onto the two blocks, threads hanging down. Press each head down until it rests on the copper.
7. Mix the epoxy. Run a thin bead round each of the three heads with the toothpick, into the gap between head and pocket. Nothing may stand above the plate's face and nothing may reach the thread or the copper's contact faces. <!-- src: README 5 -->
8. Leave it until the leftover on the card can't be dented with a fingernail, at least 1 hour. That time is our own caution ⚠️: follow the pack if it says longer.

![Bay plate from above with the three copper parts, and from below with the three glued heads](fig/09-bay-copper.png)

**Check:** each bolt stands square to the copper, and its head is flush with or below the plate.
**If it's wrong:** glue on the thread: wipe it at once with isopropyl. Head glued while standing off the copper: warm it with hot air, push it out, clean, repeat. There is one spare M8, M6 and M10 bolt.
**One-shot parts:** the epoxy, once mixed. One pack is planned; any hardware store has more.
**Don't stop between mixing and wiping.** After that you can leave it.

### 9.15 Bay: double fuse block and shunt
*README 5 · 20 min · live: nothing*

**Why:** the fuse block goes on before the SB175, which would hide its nut.

**Have ready**
- [P8] ×1 Double fuse block, Blue Sea 2151
- [J8] ×1 Thin nut M10, 5 mm high (Bolt Depot)
- [SHUNT] ×1 Tesla shunt with its cable
- one M8 nut, borrowed from section 11's bag

**Tools:** torque wrench, 17 mm deep socket, adaptor, paint marker

1. Turn the bay right side up. Set the block's tab over the M10 bolt, on the + rail. **Right way round:** the tab with the hole points to the rear, the two fuse studs to the front, 34 mm and 60 mm from the bolt. <!-- src: bay17 2151 -->
2. Thin nut on by hand. No washer.
3. Hold the block straight along the rail and tighten: **8.1 N·m** (72 in-lb). The block's only published limit is 8.47 N·m, and at 72 in-lb the wrench stays below it even at its worst reading. <!-- src: docs/torque.md 5191/2151 mounting; wrench ±4 %, 72 x 0.11298 x 1.04 = 8.46 --> Paint a stripe.
4. Lay the shunt over the M8 bolt, on top of the − rail. **Right way round:** the front hole goes on the bolt, the circuit board's edge toward the converter side, the cable upward. <!-- src: docs/tesla-shunt.md; bay17 -->
5. Put the borrowed M8 nut on finger tight. It only keeps the shunt from falling off on the bench.
6. Coil the shunt's cable and tape it so it can't swing.

| Bolt | From the head up |
|---|---|
| M10 | head, + rail, fuse block tab, thin nut, about 14 mm of bare thread |
| M8 | head, − rail, shunt, borrowed nut |
<!-- src: stack: 25 - 3.175 - 2.5 - 5.0 = 14.3 mm -->

**Check:** the block can't be turned by hand. The shunt is level and touches the rail over its whole width.
**If it's wrong:** the socket bottoms on the bolt before it grips the nut: it needs about 19 mm of depth. <!-- src: 14.3 + 5.0 --> Use the deep one.
**Stop if:** the bolt turns with the nut: the head isn't in its pocket, or the glue hasn't set.

### 9.16 Bay: contactor
*README 5 · 25 min · live: nothing*

**Why:** the contactor is held only by its two studs. A face that isn't flat or a loose nut would get hot at full current.

**Have ready**
- [P5] ×1 Contactor, Sensata Gigavac GV141BAX (DigiKey)
- [J14] ×2 Disc spring M8 (McMaster)
- the two M8 flange nuts that came with the contactor

**Tools:** straightedge, caliper, torque wrench, deep socket for the supplied nuts (13 mm expected, measure ⚠️), paint marker, folded towel

1. Hold the straightedge across both terminal faces of the contactor. It must touch both, and nothing between them may stand higher. <!-- src: README 5 (C4) -->
2. Measure the flange of a supplied nut: at most 18.5 mm, so that it fits in the plate's 19 mm hole. We expect 17 mm ⚠️. <!-- src: bay17 relief 19; flange est. -->
3. Find A1 and A2 on the contactor. A1 goes to the in-bar, toward the front and the converter side. A2 goes to the + rail, toward the rear and the strip side. The body therefore sits at 45°. <!-- src: bay17 GV14; docs/contactor-mounting.md -->
4. Hold the bay on its long edge and push both studs through the copper from above.
5. From below, a disc spring on each stud. **Right way round:** hollow side toward the copper, raised middle toward the nut. It must lie free inside the big hole and touch copper, not the plate.
6. Both nuts on by hand, flange toward the spring. Turn them until they touch, one after the other, so the contactor pulls down evenly.
7. Lay the bay upside down on the towel, resting on the contactor. Tighten in turns: **8 N·m** (71 in-lb) on each. The maker's limit is 10. <!-- src: docs/torque.md GV14 -->
8. Paint a stripe across each nut and stud.

**Second person:** useful in lines 4 to 7, to hold the contactor against the copper.

From the contactor down: terminal face, copper, disc spring, nut. <!-- src: README 5; bay17 -->

![Section through one contactor stud: copper, disc spring in the plate's hole, nut](fig/09-contactor-stack.png)

**Check:** about 2.5 mm of thread shows past each nut ⚠️ (from a scaled drawing). A strip of paper can't be pushed between terminal and copper.
**If it's wrong:** thread doesn't reach the nut's end: the disc sits on the plate's edge or is upside down. Undo and look. Fitted upside down, its raised middle lies on the copper. There are 8 spare disc springs.
**Stop if:** the straightedge rocks. Don't pull it flat with the nuts; the contactor goes back.

### 9.17 Bay: SB175 contacts and housing
*README 5 · 30 min · live: nothing*

**Why:** this is the pack's main plug. The wrong way round it reverses everything you connect.

**Have ready**
- [P11b] ×2 SB175 contact with 1/4-20 stud, 180BBS (DigiKey)
- [P11a] ×1 SB175 housing, grey (DigiKey)
- [J15] ×2 Flat washer 1/4 in (Bolt Depot)
- [J13] ×2 Disc spring M6 (McMaster)
- [J16] ×2 Nylon lock nut 1/4-20 (Bolt Depot)
- anti-seize

**Tools:** torque wrench, deep 7/16 in socket (McMaster 5543A76, 36 mm deep inside; a shallow one bottoms on the stud), multimeter, paint marker

1. Put a contact through the D-shaped hole of each rail, stud down, 104.6 mm and 131.4 mm from the plate's rear edge. <!-- src: g10_bay DXF --> **Right way round:** both flats toward the converter side. The hole lets it in only one way. <!-- src: README 5 -->
2. A thin smear of anti-seize on both threads. Stainless nuts seize without it. Keep it off the copper.
3. From below, on each: flat washer, disc spring, lock nut. **Right way round:** the spring's hollow side faces the washer, its raised middle the nut.
4. **7.9 N·m** (70 in-lb) on each. <!-- src: docs/torque.md SB175 studs; Anderson 70 in-lb --> The D-hole holds the contact. Never grip its nose with pliers: that's the plug's contact face.
5. Paint a stripe on both.
6. Slide the housing down over both contacts until each nose snaps over its spring. If it only fits turned by 180°, turn the housing. Never turn the contacts. <!-- src: README 5 -->
7. Meter on continuity. One tip on the shunt, the other on each contact. The one that beeps is **−**. <!-- src: README 5 -->
8. The other contact must beep to the fuse block's metal. It is **+**.
9. Write + and − on the housing, on top and on the side you'll see from outside.

From the contact down: contact, copper, plate, flat washer, disc spring, lock nut, with about 7 mm of thread past it. <!-- src: 25.4 - 18.3 -->

**Check:** the − contact and the + contact don't beep to each other. − is the rear one.
**If it's wrong:** + and − beep to each other: something bridges the rails. Look for a chip or a tool before anything else.
**Stop if:** a contact turns in its hole while you tighten. The D no longer holds it.
**One-shot parts:** a lock nut's nylon ring grips best the first time. If one comes off, use a new one: 4 ordered for 2 places.

### 9.18 Bay: park the contactor's own leads
*README 5 · 5 min · live: nothing*

**Why:** the plug lead C04 is joined on only after the control board's tests. The bay doesn't wait for that: its shake test and its 24 h start now.

**Tools:** tape, the bay (from 9.17)

1. Leave the contactor's two thin leads at full length. Don't cut them.
2. Tape over each bare end separately.
3. Coil both loosely and tape the coil to the contactor's body, clear of the nuts and the copper.

**Check:** no bare wire shows, and the coil doesn't move when you shake the bay.

### 9.19 Bay: shake and drop test, start of the 24 h wait
*README 5 · 10 min · live: nothing*

**Why:** the maker wants the contactor screwed down by its ears. Here only its studs hold it, so this test is what we have instead. <!-- src: docs/contactor-mounting.md; README 5 (C3) -->

1. Hold the bay with both hands and shake it hard for about 10 seconds in each direction.
2. Lay a folded towel on the bench. Lift one end 2–3 cm and let it drop. Do the other end. <!-- src: README 5 -->
3. Look at the stripes on both contactor nuts and at the copper under its terminals.
4. Write down the date and time. **The 24 h wait of the bay starts now.** It is our own rule: pressed joints settle in the first day, and neither nut can be reached in the pack. <!-- src: README 5; docs/torque.md Order -->

**Check:** no stripe is broken, no bar has moved, nothing rattles.
**Stop if:** the contactor has moved at all. Tell the design agent before going on: it then gets screws through its ears. <!-- src: contactor-mounting option B -->

### 9.20 Deck 1: posts and charger
*README 2 · 60 min · live: nothing, wall cord away from the bench*

**Why:** the charger's leads, its mains plug and its bracket screws can't be reached once deck 1 lies in the pack.

**Have ready**
- [X9] ×1 Deck 1, G10, 6.35 mm
- [D1] ×5 Standoff M4, 25 mm, nylon (DigiKey)
- [D4] ×4 Standoff M4, 50 mm, nylon with brass thread (DigiKey)
- [D2] ×9 Nylon pan head M4 x 12 (Bolt Depot)
- [D5] ×4 Flat washer M4 (Bolt Depot)
- [CHG] ×1 Charger, MEAN WELL NPB-360-12TB, set in section 8
- [X8] ×2 Charger bracket
- [D10] ×2 Button head M3 x 5 (Bolt Depot)
- [D11] ×2 Button head M3 x 16 (Bolt Depot)
- [D12] ×2 Nylon lock nut M3 (Bolt Depot)
- [P21] ×2 Dome bumper, clear (McMaster)
- C10 and C12 (from section 6)
- C15 with the inlet on it, tested, both earth rings taped to the inlet (from 6.28)

**Tools:** large torque driver with PH2 bit, 2 mm key, 5.5 mm spanner, ruler, luggage scale, isopropyl

1. Look at the charger's settings once more: rocker on I and taped, 2-stage, 14.2 V written on it. Nothing can reach them later. <!-- src: README 0a, 2 -->
2. Lay deck 1 with its top up. The front edge is the one with two round holes close to it; the rear edge has two open slots. The two windows are near the strip side. <!-- src: deck1 DXF -->
3. Fit the 5 bay standoffs, screws from below. From the rear edge / strip-side edge: 21/52, 101/7, 196/7, 242/54, 246/6 mm. <!-- src: deck1 DXF, 2026-12-24 --> Finger tight, then a quarter turn. <!-- src: docs/torque.md nylon -->
4. Push each M3 × 5 screw through a bracket and turn it into the charger's side by hand. Use the two side holes on the strip side, 44.7 and 151.1 mm from the terminal end ⚠️ (scaled from a photo; the bracket's slot gives 2 mm each way). The head must seat before the screw feels stiff. The maker gives no greatest depth. <!-- src: README 2; bay17/tower17 charger -->
5. Snug both brackets, feet pointing outward, bottoms level with the charger's bottom.
6. Terminals: C10's bare end (red) into V+, C12's (black) into V−. The strands are 12–13 mm bare and not tinned, and go in from above. **1.5 N·m** each. <!-- src: README 2; docs/torque.md charger block --> V+ is the one nearer the converter side. Trust the print on the case, not the position.
7. Pull each lead with 20 N (about 2 kg on the scale). Nothing moves. <!-- src: README 2 -->
8. Look at C15 first: inlet on, three slots tested, 500 V reading written down in 6.28. No bare wire end may be left on it, because nothing is soldered or crimped on it later. Then push C15's plug into the charger's inlet and slide its red lock home. This comes before the post in line 11: the plug needs 18.5 mm to come out and later has 10. <!-- src: README 2 -->
9. Set the charger on deck 1, terminals to the rear, 34 mm in from the rear edge, its long side flush with the converter-side edge. <!-- src: tower17 charger vs deck1 -->
10. Two M3 × 16 screws up from below through deck and bracket foot, lock nuts on top. The front screw sits at the forward end of its slot. This keeps it clear of a cell stud. <!-- src: README 2 --> Tighten until the bracket no longer shifts, no further: no torque figure exists for this joint ⚠️.
11. Fit the four 50 mm posts, screws from below, **one M4 washer under each post**. From the rear edge / strip-side edge: 24/73, 13/107, 119/51, 271/153 mm. <!-- src: deck1 DXF; README 2 --> Finger tight, then a quarter turn.
12. Bring C15's three wires forward, one above the other, outside the front post on the converter side. No bend tighter than 8 mm. <!-- src: README 2 --> Coil the rest loosely, lay the inlet on the coil and tape both to the front edge. The two earth rings stay taped to the inlet's body. Tape over the inlet's three pins too: no wall cord goes in before section 13.
13. Coil C10's free end with its push-on and C12's ring separately. Tape them so they can't touch.
14. Wipe the charger's top. Stick on the two domes, 8 mm in from its converter-side edge, 62 and 130 mm from its terminal end. <!-- src: README 2 -->

![Deck 1 finished, from above: posts, standoffs, charger, brackets, domes, wire paths](fig/09-deck1.png)

**Check:** meter from V+ to V− lead ends: no short. Tug the C13 plug: it stays. Count 5 short and 4 long posts, 4 washers.
**If it's wrong:** a side screw goes stiff before its head seats: stop, take it out and put a 0.5 mm washer under the head. <!-- src: README 2 --> A post's thread turns without gripping: use the spare; there is one of each length.
**One-shot parts:** the domes don't stick twice (144 in the pack, 2 needed). Nylon screws snap if you go past the quarter turn: 11 ordered, 9 used here, so 2 spare.
**Stop if:** a side screw touches something inside the charger or the case rattles afterwards. Don't connect that charger.

Lowering deck 1 onto the cells belongs to section 11.

### 9.21 Deck 2: inverter and board posts
*README 9 · 60 min · live: nothing, but the inverter's capacitor may hold charge from section 8*

**Why:** the holes come small and untapped, so that you can check them against the real inverter before you cut a thread.

**Have ready**
- [X10] ×1 Deck 2, G10, 3.2 mm
- [INV] ×1 Inverter, MEAN WELL NTS-400P-112, checked in section 8
- [S8] ×4 Round spacer 3 mm, nylon (DigiKey)
- [D9] ×4 Button head M3 x 8 (Bolt Depot)
- [S5] ×2 Flat washer M3 (Bolt Depot)
- [D6] ×4 Standoff M3, 45 mm, nylon (DigiKey)
- [D7] ×4 Nylon pan head M3 x 8 (DigiKey)

**Tools:** M3 tap and handle, 2 mm key, multimeter, ruler, isopropyl

1. Measure volts across the inverter's DC input. Under 1 V: go on. More: wait and measure again.
2. Lay deck 2 with its top up and set the inverter on it, DC end to the rear. All four corner holes must line up with the four 2.5 mm holes, 174.6 mm apart along the deck and 88.6 mm across. <!-- src: README 9; deck2 DXF -->
3. Take the inverter off. Tap the four holes M3 by hand, straight through. G10 dust itches and hurts the lungs: glasses on, wipe it up damp, don't blow. There is no oil in this one.
4. Try a D7 screw (nylon M3 × 8) in both ends of each 45 mm post: at least 13 turns by hand without touching the bottom. <!-- src: README 9 -->
5. Fit the four posts on top, screws from below. From the rear edge / strip-side edge: 48.5/17.5, 48.5/74, 253.5/41, 253.5/74 mm. <!-- src: deck2 DXF --> Finger tight, then a quarter turn.
6. Put a 3 mm spacer over each tapped hole and lay the inverter on them. **Right way round:** DC end to the rear, the end with the mains strip to the front.
7. Find its earth corner, the one with the larger hole (5.5 mm; the others are 3.5). <!-- src: inverter drawing, tower17 --> One M3 washer goes on that spacer under the board, the other under the screw head.
8. Four M3 × 8 screws by hand, then snug with the key's short end. No torque figure exists for tapped G10 ⚠️.
9. Trial fit: set deck 2 on deck 1's four posts, with an M4 washer on each post. Borrow the washers from section 11's bag, and put them back afterwards. <!-- src: README 9 -->
10. Look between the decks with a lamp. The four board-post screw heads must clear the charger's top. The model gives 0.5 mm, and the charger may be 1 mm taller. <!-- src: README 9 -->

![Deck 2 finished, from above, with the earth corner and the four posts; and the gap over the charger from the side](fig/09-deck2.png)

**Check:** a strip of paper slides between each screw head and the charger. No M3 screw tip stands out under deck 2 by more than the charger allows: the strip passes there too.
**If it's wrong:** a head touches: take deck 2 off and file that nylon head flat until paper passes. Tips touch: a 3 mm spacer is missing. <!-- src: README 9 -->
**If a hole doesn't line up:** don't drag the tap across. Write down by how much and ask.
**One-shot parts:** deck 2 and its four threads, no spare. Nylon M3 screws: 10 ordered, 7 needed. Posts: 5 for 4 places.

The plugs and the control board follow in 9.22.

### 9.22 Deck 2: plugs, fan and control board
*README 9 · 45 min · live: nothing, but measure the inverter's input first*

**Why:** the control board covers the inverter's plugs, so they go in before it. In the pack there is no room to do it.

**Have ready**
- deck 2 with the inverter (from 9.21), the finished control board (from section 7)
- [D7] ×3 Nylon pan head M3 x 8 (DigiKey)
- [V09] ×1 Cable C09 with the fan (cable vendor)
- [V06] ×1 Cable C06 inverter on/off (cable vendor)
- C13, two red wires, and C14, two black wires (from section 6)

**Tools:** Phillips screwdriver, multimeter, tape

1. Meter across the inverter's DC input: under 1 V.
2. Fan: push C09's three-way plug onto the socket marked CN100, from above, under the edge of the inverter's cover. <!-- src: README 9; sheet C09 --> Lay the fan on the deck. Its lead is only 110 mm long, so never let it hang. <!-- src: sheet C09 -->
3. Push C06's white two-way plug onto CN301, from the side. Its two wires may go either way round. <!-- src: README 9; sheet C06 (dry contact, polarity free) -->
4. Push three of the four power plugs in from the side: red lower (the 340 mm wire), red upper (280 mm), black lower (170 mm). Each must click. <!-- src: README 9; sheets C13, C14 -->
5. The black upper wire (290 mm) stays out. It is plugged in section 11. Keep it with the bay. <!-- src: README 9, 13 -->
6. Wrap each of the three rings in Kapton and tape the wires to the deck.
7. Set the control board on its four posts. **Right way round:** the flex connector J1 to the rear, the row with the shunt connector J2 on the strip side, the LED connector J5 to the front. <!-- src: spec/interface.md connector positions -->
8. Fit three nylon screws. The fourth hole, marked CHASSIS, at the rear on the strip side, stays empty: it gets a steel screw and the earth reference wire in section 11. <!-- src: README 9b; docs/torque.md BMS row --> Finger tight, then a quarter turn.
9. Plug C06's other end into J7, on the converter side. <!-- src: spec/interface.md J7; harnesses.md -->

![Deck 2 with the control board on, the plugs at the inverter's rear, and the empty CHASSIS hole](fig/09-deck2-board.png)

**Check:** pull each plug lightly: none moves. Meter from the red rings to the black ring on ohms: no lasting short (the reading may climb while the capacitor charges).
**If it's wrong:** CN100 or CN301 loose: take the board off again, three screws, and push it home. A power plug won't click: its contact isn't seated in the housing; go back to its step in section 6.
**Stop if:** the board rests on anything but its four posts. It must not be bent.

### 9.23 One day later: second tightening and the last tape
*README 5 · 25 min · live: nothing*

**Why:** both kinds of joint settle in the first day, and in the pack no tool reaches them.

**Do this at least 24 h after 9.19.** The 24 h are our own rule; no maker asks for them. Longer is fine, shorter isn't.

**Tools:** torque wrench, sockets from 9.16 and 9.17, paint marker of another colour, Kapton tape

1. Contactor nuts again: **8 N·m** (71 in-lb) each. <!-- src: README 5; docs/torque.md --> Watch the stripe: note how far each one moves.
2. SB175 nuts again: **7.9 N·m** (70 in-lb) each.
3. A second stripe in the new colour.
4. Two layers of Kapton over the nut on A1, the contactor stud nearest the front. Cover the thread's end and the copper you can see round it. A short there would skip the main fuse's limit: about 12 kA (an estimate) against the 10 kA the fuse can break. <!-- src: README 5; docs/fuses.md section 7 -->
5. Repeat the earth test of 9.13, at least 24 h after the joints were made. Write the values beside the first ones.

**Check:** the nuts moved less than a quarter turn (our own limit ⚠️, no maker gives one). The earth readings are at 0.1 Ω or less and close to yesterday's.
**If it's wrong:** a nut turned further than a quarter turn: wait another day and repeat. If it moves that much again, take the joint apart and look for a spring that is upside down or caught on the plate.

**For the dry fit in section 10:** take the borrowed M8 nut off the shunt and put it back in its bag. Set the bay on deck 1's five standoffs and hold it with five nylon M4 × 10 screws, borrowed from section 11. <!-- src: README 0c; hardware-bom D3 -->

The contactor's plug lead goes on later, after the board tests: step 6.25.

**You can stop here.** The shell, the bay and both decks can wait as long as you like; none of them holds a cell. Next is the cell module, section 10.
