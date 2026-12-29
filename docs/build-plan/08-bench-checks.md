## 8. Bench checks of the bought parts

At the end of this section every bought part has been switched on, measured and set, and the ones that can't be reached later are right. You need the parcels from section 4 and the bench supply from 3.5. Step 8.3 also needs cables C13 and C14 from section 6, steps 8.11 and 8.14 the vendor's cables. All 14 steps take about 4 h 25 min. You can stop after any step. No cell is used here: keep the cells covered and out of reach.

Two steps have mains voltage on the bench: 8.1 and 8.3. Read section 2 again before them, and have a second person in the room.

### 8.1 Charger: set it to 14.2 V
*README 0a · 35 min · live: 120 V AC at the wall cord and inside the charger; 14 V at its two screws*

⚠️ **Never tried on this charger.** MEAN WELL doesn't state outright that it gives a voltage with nothing connected. Its manual limits the no-battery cut-off to the 450 W model and larger, so it should. <!-- src: NPB/NPP manual Ver 13 p.70, 8.1.7 -->

**Why:** the factory setting is three stages and 14.4 V, wrong for this pack. Once deck 2 is on, neither the switch nor the trimmer can be reached.

**Second person:** in the room, because there is mains on the bench.

**Have ready**
- Charger [CHG], wall cord [P15], Kapton tape
- For the fallback only: 12 Ω, 50 W resistor [R12], screwed to a piece of bare metal, with two clip leads

**Tools:** multimeter with clip leads, small insulated screwdriver, a wooden stick

The end with the screw terminals has, on its left from top to bottom: status light, slide switch marked "3 stage 2", trimmer "Io Adj.", trimmer "Vo Adj.". The other end has the rocker switch and the mains inlet. <!-- src: NPB manual p.27 panel drawing -->

1. Wall cord out. Nothing on the output screws.
2. Push the slide switch to the **2** side with the stick. **This comes first:** it changes the voltage you trim from.
3. Clip the meter to V+ (red) and V− (black), DC volts. Pull at both clips: neither may slip, touch the other or touch the case.
4. Rocker to **I**. One strip of Kapton over it, so that nothing can knock it off.
5. Cord into the charger, then into a **GFCI outlet**, tested first as in 3.6. One hand behind your back. From here the wall plug is your switch.
6. **Go or no go:** watch for 10 s. A steady **13.8 V or 14.4 V** is good. MEAN WELL's two documents disagree on which. Write down yours: ____ V. <!-- src: NPB-360 spec 2026-07-06 p.4 (13.8), manual p.39 (14.4) -->
7. Turn **Vo Adj.** slowly to **14.20 V**. Its range is 10.5 to 15.2 V. Don't touch Io Adj.: that is the charging current, and it stays as delivered. <!-- src: NPB-360 spec -->
8. Pull the cord from the wall. Wait 10 s. Plug in again and read: ____ V.
9. Cord out of the wall, then out of the charger. Watch the meter until it is under 1 V. Take the clips off.
10. Kapton over the slide switch and Vo Adj. Write "14.2 V, 2-stage" and the date on the charger.

**No steady voltage in action 6?** Then it may want a load:

1. Cord out of the wall. Wait until the meter shows under 1 V.
2. Clip the 12 Ω resistor across V+ and V−, beside the meter. It must be screwed to metal: it takes 1.2 A and 17 W, and it is rated for only 14 W in free air.
3. Cord in, repeat actions 6 and 7 in **under a minute**, cord out. Don't touch the resistor: it gets hot.
4. Need longer? Let it cool for 10 minutes between tries.

Don't use the bench supply as a stand-in battery. Most supplies can't take current in.

**Check:** 14.15 to 14.25 V, the same after the second start.
**If it's wrong:** nothing with the resistor either: check rocker, cord and wall socket. The second reading differs by more than 0.05 V: trim again and repeat 8. It ends below 14.2 V: the slide switch isn't fully over.
**Stop if:** the voltage wanders, or can't be brought under 14.6 V, the pack's upper limit. Send the charger back.

**Right way round, later in the pack:** V+ to the relay's lead, V− to the shunt side. A battery connected backwards blows a fuse **inside** the charger, and it goes to the maker. <!-- src: NPB/NPP manual p.69 -->

![Charger's terminal end: status light, slide switch at 2, two trimmers, V+ and V−](fig/charger-settings.png)

### 8.2 Charger: side screws by hand
*README 2 · 10 min · live: nothing, cord out*

**Why:** MEAN WELL gives thread 5 mm deep in the sides, but no figure for what lies behind it. A screw that bottoms feels tight and holds nothing.

**Have ready**
- Charger (from 8.1), brackets [X8], bag CHARGER SIDES

**Tools:** 2.0 mm L-key

1. Hold a bracket on the side of the charger that will face the minus-y wall, its foot level with the bottom.
2. Turn one M3 × 5 screw in with your fingers and the key's long arm, no force.
3. Do the same at the other hole.
4. Take both out. The brackets go on for good in section 11.

**Check:** the head sits flat on the bracket and the screw never got stiff before that. 5 mm of screw less 1.6 mm of bracket leaves 3.4 mm in a 5 mm thread.
**If it's wrong:** stiff before the head sits: put a flat M3 washer [S5] under the head, 0.5 mm thick, and try again. Take it from the four spare ones. <!-- src: README step 2; hardware-bom.md S5 DIN 125, 12 bought, 8 needed -->
**Stop if:** you hear or feel something move inside the charger.

### 8.3 Inverter: switches, first run, and is its output floating?
*README 0a · 45 min · live: **120 V AC** at the inverter's output from step 7 to step 11, and again in step 13*

**Why:** the maker doesn't say whether the inverter's neutral is tied to its case. If it is, one hand on the live wire and one on the case is a full shock circuit, and the outlet needs a GFCI. ⚠️ Only measuring answers it.

**Second person:** in the room, because 120 V stands on open metal.

**Have ready**
- Inverter [INV], cables C13 and C14 (from section 6), cable C16 [V16] if it's here

**Tools:** multimeter, two insulated clip leads, bench supply

1. Four small slide switches: **1 on, 2 on** (120 V), **3 off** (60 Hz), **4 off** for this test. <!-- src: NTS-400P manual DIP table -->
2. Unpowered, meter on ohms. Measure from the earth pin of the output plug CN500 (pin 1, FG) to pin 6 (L), then to pin 4 (N). Write both down.
3. Plug C16 into CN500 and tape its three stripped ends to a dry board, at least 50 mm apart. No C16 yet: put clip leads on pins 4 and 6 and on the case instead, each with its own insulated clip, none touching another.
4. Meter's clips on L and N, meter on **AC** volts, 200 V range or higher.
5. Supply off. Red rings of C13 to supply plus, black rings of C14 to supply minus. Plug red to red, black to black. Look twice: turned round, two fuses inside the inverter blow and it goes back to the maker. <!-- src: NTS-400P manual reverse polarity -->
6. Supply to 12.8 V, limit 5 A.
7. Hands away from the output. Supply on.
8. Read L to N.
9. Supply **off**, move one clip to FG: N to FG. Supply on, read. Off again.
10. Move the other clip: L to FG. On, read, off.
11. Wait until the meter shows 0 V AC before you touch anything at the output.
12. Supply off. Switch 4 to **on**. That is the saving mode it keeps in the pack: about 1.2 W instead of 10 W with nothing plugged in. <!-- src: NTS-400P spec no-load -->
13. Does the fan socket CN100 stay live without a load? The output can be live again, so clips first, supply on after. Nothing on the output, meter on DC volts, clips on CN100 pin 1 (+) and pin 2 (−). Supply on, wait 1 min: `____ V`. Supply off, join the two pins of CN301 (remote off), supply on: `____ V`. Supply off, take the bridge out again. About 0 V means the pack's fan stands still whenever only the DC outlet is in use. The manual says so for the saving mode ⚠️; send both readings to the design agent. <!-- src: NTS/NTU manual 5.1.2 "Fan stops at power saving mode"; CN100 pins NTS-400P-SPEC -->

| Reading | Floating | Neutral tied to earth |
|---|---|---|
| Ohms, N to FG, unpowered | very high | near 0 |
| AC volts L to N | about 120 | about 120 |
| AC volts L to FG | near 60 | about 120 |
| AC volts N to FG | near 60 | near 0 |

<!-- src: README 0a inverter bullet -->

**Check:** L to N about 120 V, and the other two clearly in one column. Final switch positions: 1 on, 2 on, 3 off, 4 on. Status light green while running.
**If it's wrong:** L to N about 110 V: switch 1 is off, the factory position. Status light orange: saving mode or remote off, check switch 4 and that nothing joins the two pins of the remote plug. Red: fault. The supply drops into its current limit when you switch on: the input capacitors are charging, give it 2 seconds. No start below 12.5 V after a shutdown is normal. <!-- src: NTS-400P manual LEDs, restart 12.5 -->
**Stop if:** the readings are in the right column. Then don't use the plain outlet until a GFCI is in, and tell the design agent: the insulation monitor counts on a floating output ⚠️.

**Why switch 4 is off for the test:** in saving mode the inverter only wakes for a load of about 10 to 15 W, so without a load the readings jump about.

### 8.4 Inverter: do the sockets sit where the cables expect them?
*README 0a · 10 min · live: nothing, supply off*

**Why:** the cable lengths come from a drawing with ±1 mm, and the sockets were once drawn in the wrong places. A cable that is 10 mm short can't be stretched.

1. Turn the inverter so that you see its long edge next to the **black** DC pair. Measure from that edge to the middle of each socket.

| Socket | What it is | From that edge, mm |
|---|---|---|
| DC input, black pair | two Powerpole contacts | 15.1 |
| DC input, red pair | two Powerpole contacts | 22.7 |
| CN100 | fan, 3 pins | 54.5 |
| CN301 | on and off, 2 pins | 63.5 |
| CN500 | mains out, 6 pins | 78 |

<!-- src: lanes/pcb/cables/README.md rev AC table, NTS-400P spec p.6 ±1 mm -->

2. Try the bought mating leads or the vendor's cables: C06 in CN301, C09 in CN100, C16 in CN500.

**Check:** each within 2 mm of the table; plugs click in.
**If it's wrong:** more than 3 mm off: measure the distance and hold off on cutting C13 and C14, whose length depends on it.

### 8.5 Contactor: faces, studs, leads
*README 5 · 15 min · live: nothing*

**Why:** the contactor hangs on its two studs alone. A bump of plastic higher than the copper faces would carry the clamp force, and the joint would run hot.

**Have ready**
- Contactor [P5] with its two flanged nuts, one disc spring [J14] to try

**Tools:** straightedge, calipers

1. Lay the straightedge across both copper faces, against the light, in three directions.
2. Run both flanged nuts down by hand and off again. Measure the flange: at most **18.5 mm** across. <!-- src: hardware-bom.md J12 -->
3. Measure how far each stud stands above its copper face: about 16.8 mm (±0.5). <!-- src: Sensata GV14 sheet 72.5 - 55.7 -->
4. Look at the leads: red is X1, plus; black is X2, minus. About 380 mm long.
5. Find the marks beside the two studs: A1 (+) and A2 (−). Go over them with the permanent marker. **They matter:** the maker rates the contacts for switching off current that flows from A1 to A2. ⚠️ Another drawing on the same sheet says T1 and T2. If the body shows those, or nothing, photograph it for the design agent before section 9. <!-- src: Sensata GV14 sheet, application notes -->

**Check:** the straightedge touches both copper faces and no plastic. Light under it only over the plastic.
**If it's wrong:** plastic stands proud: photograph it with the straightedge on. Don't file the part. Nuts missing from the box: Bolt Depot 12010 fits. <!-- src: hardware-bom.md J12 -->

### 8.6 Contactor: close it, measure it
*README 5 · 25 min · live: 12 V on the coil and the test circuit*

**Why:** this is the pack's only main switch. It must close, hold with little current, and open every time.

**Have ready**
- Contactor (from 8.5), 12 Ω load resistor [R12] bolted to a piece of metal

**Tools:** bench supply, multimeter, clip leads

The maker gives **no coil resistance**: a circuit inside switches from a strong pull-in winding to a weak holding one, so an ohmmeter shows nothing useful. Judge it by the holding current. <!-- src: Sensata GV14 sheet: dual coil, pick-up 3.9 A max 75 ms, hold 0.23 A at 12 V -->

1. Meter on beep, studs A1 to A2: open. Each stud to each coil lead: open.
2. Supply at 12.0 V, current limit **5 A**. It needs up to 3.9 A for 75 ms. With a lower limit it chatters.
3. Red lead to plus, black to minus. Lay the contactor on its side, away from your fingers.
4. Supply on: one loud clack. Read the current after 2 seconds.
5. Studs: beep. Supply off: a clack, no beep. Repeat ten times.
6. Turn the voltage down from 12 V slowly while it's closed. It lets go below about 0.5 V. <!-- src: GV14 sheet drop-out -->
7. Now the contacts. Output off. Supply plus also to stud A1. Stud A2 to one end of the 12 Ω resistor, its other end to supply minus. The coil stays connected as before.
8. Supply on at 12.0 V. The display shows about 1.2 A: 1.0 A through the contacts and the rest in the coil.
9. Meter on millivolts, probes on the two **studs**. Read. The resistor gets hot: 12 W.
10. Off. Take everything apart.

| What | Expected | Limit |
|---|---|---|
| Holding current at 12 V | about 0.23 A | 0.15 to 0.30 A ⚠️ my limits |
| Closing | first time, ten times out of ten | |
| Studs, open | no beep | |
| Drop across the studs at 1 A | 0.3 mV | 0.4 mV is the maker's maximum; a hand meter can't tell it apart, so above **1 mV** is wrong |

<!-- src: Sensata GV14 sheet: contact resistance 0.3 typ, 0.4 max mohm -->

**Check:** all four rows. If you also have a 12 V adaptor for the coil, the supply can send 5 A through the contacts: 1.5 mV, at most 2 mV. A better test, not required.
**If it's wrong:** a buzz instead of a clack: the current limit is too low or the leads too thin. Holding current around 4 A for more than a second: switch off at once, the inner switch-over has failed. More than 1 mV: probes on the studs, not on the clips, then close it ten more times and measure again.
**Stop if:** it doesn't open every time. Don't build it in.

Later, measure the coil on the board's own plug again in section 7. On the record sheet, write the **holding current** in the contactor's line, not ohms.

### 8.7 Charger relay: terminals, coil, tabs
*README 9a · 20 min · live: 12 V on the coil*

**Why:** its four tabs look alike, and it is lying on its side with no room to try once the flex is down.

**Have ready**
- Relay [RLY], one yellow push-on from the trial crimps in section 6

**Tools:** multimeter, bench supply, calipers

1. Read the numbers beside the tabs: **30** and **87** are the contact, **85** and **86** the coil. Write them with a pen on the relay's side.
2. Ohms, 85 to 86: **81 to 99 Ω**. <!-- src: TE V23134-F4 coil table 052: 90 ohm ±10 % -->
3. Beep, 30 to 87: open.
4. Supply at 0 V, limit 0.3 A, to 85 and 86. Either way round: nothing inside depends on polarity in this version. <!-- src: TE sheet: no suppression for coil code 052 -->
5. Turn the voltage up slowly. It clicks by **7.2 V** at the latest. 30 to 87: beep. <!-- src: TE coil table -->
6. At 12 V read the current: about 0.13 A.
7. Turn down slowly. It opens somewhere above 1.6 V.
8. Take the supply off with its output button, not by pulling a clip: the coil gives a kick when it's cut.
9. Compare the tabs with your readings from 6.1a. TE's drawing says 6.3 × 0.8 mm, but only the calipers prove it for this relay. Not measured yet? Do it now, **before any push-on is crimped**.
10. Push the yellow push-on onto tab 30, then pull it off with your hand. It should need a firm pull. Hold the relay's body, not the tabs.
11. Lay an M4 × 12 button head in the ear's hole. The head must cover the edge of the hole all round: it is 7.6 mm across.

**Right way round, later:** the ear lies on deck 2 and the tabs face the converters. 30 and 87 swapped still works; a coil lead on 30 or 87 doesn't, and the ohm reading in action 2 shows it.

**Check:** 81 to 99 Ω, closes by 7.2 V, opens above 1.6 V, push-on tight.
**If it's wrong:** push-on slides on loosely: the tab is 4.8 mm, wrong relay, swap it. The screw head falls into the ear: put a spare M4 washer under it in section 11. <!-- src: README 9a -->
**Stop if:** it doesn't open. A relay that sticks can't end a charge.

![Relay from the pin side with 30, 85, 86 and 87 marked](fig/06_relay_pins.png)

### 8.8 Tesla shunt
*README 5 · 20 min · live: up to 5 A at under 1 V*

**Why:** there is no maker's sheet for it. Everything we know was measured on this one. ⚠️

**Have ready**
- Shunt [SHUNT]

**Tools:** multimeter, bench supply, two M8 bolts with nuts, magnifier

1. Look at the small board, its connector and the lead: no crack, no bent pin.
2. Look at the lead's plug: 2 × 4 or 2 × 5. Step 6.23 says what each means. The contact numbers below are those at the shunt's own connector.
3. Beep between contact **6** (ground, black on our drawing) and the copper bar: joined. That is ground. <!-- src: tesla-shunt.md pin map -->
4. Contact **1** (5 V) to the bar: must not beep.
5. Bolt the supply's leads to the bar's two holes, output at 5 A as in 3.5.
6. Millivolt probes on the bar itself, just inside the two bolts. Read, then off.
7. Mark the end the cell side goes to with **A**, the other **B**. ⚠️ We took it from the ground bond on one bolt, and that isn't conclusive. The board's own test in section 7 shows the sign.

**Check:** about 0.1 mV at 5 A (about 20 µΩ ⚠️ own measurement). That is one step of a hand meter, so it only shows that nothing is badly wrong. Contact 6 beeps to the bar.
**If it's wrong:** over 0.5 mV: a probe is on a bolt instead of on the bar. A swapped A and B isn't dangerous for the copper: the current only shows the wrong sign, and it's found before the first charge.
**Stop if:** contact 1 beeps to the bar. Don't plug it into the control board.

### 8.9 Fuses and fuse blocks
*README 5, 6, 15 · 15 min · live: nothing*

**Why:** the fuse sits like a washer on an insulated stud. If the stud weren't insulated, the current would go round the fuse, and the pack would have none.

**Have ready**
- Blocks [P7] and [P8], fuses [P9a], [P9b], [P9c]

**Tools:** multimeter

1. Single block, no fuse on it. Beep from the **stud** to the block's **copper base**: open.
2. Double block: each of its two studs to the base: open. Stud to stud: open.
3. Each fuse, from its top metal face to its bottom one: beeps.
4. Drop the 250 A fuse on the single block's stud, nut on by hand. Stud to base: beeps now. Take it off again.
5. Try the 50 A and the 30 A on the double block the same way, then take them off.
6. Put each fuse back in its bag. They go in one at a time in sections 11 and 12.

**Check:** open without a fuse, joined with one, for all three studs.
**If it's wrong:** a stud beeps without a fuse: look for a metal chip under it, then swap the block. A fuse that doesn't beep is blown: there's no spare.
**Stop if:** any stud is joined to its base without a fuse.

The 250 A fuse protects the pack's copper from a short. It doesn't protect the bars in front of it. It breaks up to 10 kA at 14 V. <!-- src: docs/fuses.md table -->

### 8.10 SB175 contacts and housing
*README 5 · 10 min · live: nothing*

**Why:** both contacts are alike, and so are both places in the housing. The flat on each shoulder decides how it sits.

**Have ready**
- Contacts [P11b], housing [P11a], bars [X18] and [X19]

1. Find the D: the round shoulder below each nose has one flat side.
2. Push one contact's stud through the D-shaped hole of the + rail, the other through that of the − rail. Both noses point the same way.
3. Lay the two bars side by side as in the picture: both flats face the **same** side.
4. Hold the housing against the noses and see which way round it would slide on. **Don't push it home:** its springs snap over the noses and are hard to open again.
5. Take the contacts out. They go together in section 9.

**Check:** both flats on the same side, the housing lines up. The studs are 26.8 mm apart in the bay plate. <!-- src: DXF g10_bay -->
**If it's wrong:** the housing lines up only when turned by 180°: turn the housing, never a bar. Plus and minus then swap against its marks, and a meter decides which is which in section 9. <!-- src: README step 5 -->

![SB175 contacts in both rails, flats on the same side](fig/sb175-flats.png)

### 8.11 Fan: which side blows
*README 10 · 10 min · live: 12 V*

**Why:** it must blow **into** the box. Turned round, it pulls hot air back over the inverter, and nothing tells you.

**Have ready**
- Fan on its cable C09 [V09]

**Tools:** bench supply, two thin clip leads, a strip of paper

1. Supply at 12.0 V, limit 0.5 A. Plus to the plug's pin 1 (red), minus to pin 2 (black).
2. Fingers off the blades. Switch on.
3. Hold the paper strip in front of each face. One face blows it away, the other pulls it in.
4. Write **PACK** on the frame on the side that **blows**. That side faces the cells' side of the box.
5. Switch off. Thread one fan screw 3 turns into a corner hole by hand, to feel it bite, and take it out.

**Check:** about 0.26 A or less, quiet, no scraping. <!-- src: cable sheet C09: 12 V 0.26 A -->
**If it's wrong:** doesn't turn: red and black swapped. Scrapes: look for a cable end in the blades.

![Fan with the side that blows marked PACK](fig/fan-direction.png)

### 8.12 Wall cord, inlet and outlet
*README 17 (g) · 25 min · live: nothing. The cord never goes into the wall in this step*

**Why:** L and N swapped still works, and that makes it dangerous: the fuse and switch then sit in the wrong wire. Here you find out which contact is which, while all of it lies open.

**Have ready**
- Cord [P15], inlet [P13a], outlet [P13b]

**Tools:** multimeter, tape, pen

1. The cord's wall plug: the round pin is **earth**, the **narrow** blade is **L** (live), the **wide** blade is **N** (neutral).
2. Beep from each to the three slots at the cord's other end. Mark the slots L, N and E on tape beside them.
3. No beep between any two of the three.
4. Ohms, earth pin to earth slot: about 0.04 Ω. Write it down, it is subtracted in section 12. <!-- src: README 17 (h) -->
5. Push the cord into the inlet. Beep from the narrow blade to the inlet's solder tab marked L, wide to N, round to earth. Take it out.
6. Push the cord's **wall plug** into the outlet, all the way. Beep from the three marked slots to the outlet's three lugs. Mark the lugs L, N and G.
7. Take the cord out. Try a single meter probe in one slot of the outlet: it reads open, and that's right. The outlet has shutters that only open for a whole plug.

**Check:** three single connections through the inlet, three through the outlet, none crossed.
**If it's wrong:** the plug doesn't go in: the shutters need both blades at once, push straight and firmly. L and N crossed in the cord: don't use it, get another one.

Don't snap the outlet into the lid yet: that is 12.11, after its wires are on. The soldering is on the bench too: the inlet in 6.26 and 6.28, the outlet in 6.27.

### 8.13 Antenna and its jack, tried in the lid
*README 17 (k) · 20 min · live: nothing*

**Why:** the jack's metal is joined to the pack's minus. If it touches the lid, minus and earth are joined, and the insulation monitor reports a fault.

**Have ready**
- Lid [X3], antenna [P16a], cable [P16b], two shoulder washers from [P16c]

**Tools:** two 8 mm spanners, multimeter

1. Leave the paint round the hole as it is.
2. One shoulder washer in the hole from inside, one from outside, shoulders into the hole. They meet or nearly meet: together 1.62 mm in a sheet of 1.6 mm and paint. <!-- src: README 17 (k) -->
3. Push the jack through from inside. Nut on outside, finger tight only. **No Loctite today.**
4. Ohms, the jack's thread to the lid's stud: **open**.
5. Screw the antenna on by hand. It must reach its seat before it meets the nut. It needs about 5.5 mm of thread past the nut.
6. Take everything apart. Put the coax away in a loop no tighter than 15 mm across.

**Check:** jack to lid open, antenna seated.
**If it's wrong:** the antenna stops at the nut: use a flat nylon washer of 0.25 mm on the inside. ⚠️ None is in an order. <!-- src: README 17 (k) review-c2 A1 --> The jack reads joined to the lid: a washer isn't in the hole. Turn it until it drops in.

Don't push the tiny plug at the other end onto the control board just to try it. It's rated for 30 matings. <!-- src: lid-parts.md U.FL -->

### 8.14 Button and its cable
*README 17 (e) · 10 min · live: nothing*

**Why:** the button is the only way to wake the control board. The cable is soldered to it, so its plug has to pass through the lid and the nut.

**Have ready**
- Cable C07 [V07], lid [X3]

**Tools:** multimeter

1. Take the nut off the button.
2. From outside, feed the plug through the 19.4 mm hole in the lid, then through the nut on the inside.
3. Let the button sit in its hole. Turn the nut on by hand.
4. Ohms across the plug's two contacts: open. Press: near 0. Ten times.
5. Take it out again.

**Check:** open when released, under 0.5 Ω with the leads when pressed, and it springs back each time. The switch alone is at most 50 mΩ. <!-- src: E-Switch PV1 sheet -->
**If it's wrong:** the plug doesn't pass the nut: tilt it, long side first. If it can't pass at all, note it: the nut must go on before the plug is crimped, and the cable goes back to the maker.
**Stop if:** it reads joined without being pressed. The board would never go off.
