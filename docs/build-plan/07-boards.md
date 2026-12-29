# 7. Boards and firmware

At the end of this section the sense flex carries its five thermistors, the LED board has its plug and fuse, and the BMS board is soldered, programmed and proven on the bench with no cell anywhere near it. Nothing from sections 8 to 11 has to be finished first, but bench steps 1 and 6 to 21 need the vendor cables C02, C04, C05, C07 and C08 (section 6). Allow about 23 h of work (1,380 min), plus 1 to 2 h of baking for each flex. You can stop after any step, with the supply off and USB unplugged, except between 7.24 and 7.26: those three are one evening, on one power-up. The one step that can't be undone is 7.26.

**No cell comes near the board in this section.** It is programmed and tested on the bench, on a supply, and goes into the pack only when 7.40 has passed. Nothing here has ever been done on a real board ⚠️: every step is also a test of the plan.

**Never connect a board with a bench program (the console build) to real cells.** That program can switch the contactor on for up to 5 s, without charging the capacitors first, if the battery chip lost its power while USB stayed plugged in. Only the released pack program goes near a cell. <!-- src: bringup.md a3f7ae3a header; a firmware fix is being made, the rule stays -->

**What can hurt you or the board.** Nothing here is above 15 V, so there is no shock risk. The iron and three load resistors burn. The board dies from three mistakes: a plug pulled or pushed with power on, a plug in the wrong header, and + and − swapped on the supply. Of all plugs only the button, J208, may be moved live. <!-- src: lanes/pcb/bms/design/bringup.md intro -->

**How the BMS board lies in front of you.** Parts facing up, four whitish headers along the edge next to you: J202 on the left, then J204, then J203 and J205 side by side at the right end. J206, J207 and the USB-C socket are on the far edge. J208 and the flex connector J201 are on the left edge. The two fuses are at the right. "Left", "right", "near" and "far" mean this view. <!-- src: bms.kicad_pcb rev C1 positions; note J202, J204, J203, J205 = four headers near edge -->

![The BMS board from above, with every header, pin 1, fuse and test pad named](fig/bms_top_named.png)

**When can you do what?**

| Steps | Needs |
|---|---|
| 7.1 to 7.14 | no vendor cable; 7.10 is repeated as cables arrive |
| 7.16 to 7.19 (USB only) | no vendor cable |
| 7.15 and everything from 7.20 on | C02; from 7.20 also C04 and C07 |
| 7.24 and later | also C05 |
| 7.32 | the finished power bay with the contactor in it (section 9, up to 9.23), C04 and a scope |
| 7.31a | the reset test image, C05 and a scope |
| 7.39a | the pack image, its three test images, and a scope again |
| 7.35, 7.35a and 7.40 | C08 |
| 7.36 to 7.40 | the shunt and C01, which you already have |
| 7.38a to 7.40 | the pack image, released by the firmware agent. It doesn't exist yet ⚠️ |

**How many you have.** Five BMS boards, five LED boards of which two came with their pixels fitted, five flexes. You use one board for the pack, one LED board and two flexes. The hand-fitted parts were bought for one BMS board and one LED board, plus a few spares named in each step. <!-- src: parts.csv; bms-loose.csv -->

**Mark two BMS boards now**, with a pen on the USB socket's shell. **A** is the pack's board: every step below is done on it. **B** is for practising the relay in 7.6. The other three stay in their bags. <!-- src: bringup.md "Boards" -->

Until C02 arrives there is no approved way to power the board from the supply. ⚠️ Clipping onto the test pads would bypass fuse F201, so don't. <!-- src: bringup.md steps 1 and 6 use J203; asked pcb -->

---

# Part A: the flex

### 7.1 Bake the pack flex and solder its five thermistors
*README 1 · 45 min, plus 1 to 2 h in the oven · live: nothing*

**Why:** the flex is polyimide, which soaks up moisture. Under the iron that turns to steam and can blister it. <!-- src: lanes/pcb/flex/hand/README.md step 0 -->

**Have ready**
- [FLEX] ×1 Flex with five sense rings (NextPCB)
- [NTC] ×5 Thermistor 10 k, 0603, NCU18XH103F6SRB (DigiKey)

**Tools:** oven that holds 120 °C and a separate thermometer (neither ordered yet; never used for food again), iron with a fine tip, no-clean flux pen, thin solder, tweezers, Kapton, 10× magnifier (not ordered yet), multimeter.

**Practise first** if you've never soldered on film: one of the five flexes is for that. It needs no baking and no thermistor; tin and clean a few pads on it.

1. Put the thermometer in the oven. Wait until it holds about 120 °C.
2. Lay the flex flat on a clean metal tray. Bake it for 1 to 2 h. Solder as soon as it has cooled enough to touch.
3. Lay it on the bench. Right way round: the printed side with the TH and CUT marks faces up. That is the front, and it faces up in the pack too. <!-- src: flex/design.md 5b, F.Cu = cell-top up face -->
4. Tape it down with Kapton, no closer than 10 mm to any pad you will solder.
5. Find TH1, beside the ring marked T1. **Leave the empty pair of pads beside each CUT mark empty.** The thin track next to them is the fuse of that wire. Don't bridge, scrape or cut it. <!-- src: flex/hand/README.md "Leave empty" -->
6. Set the iron to about 320 °C. Flux both TH1 pads. Put a little solder on one of them.
7. Hold the thermistor flat with tweezers and melt that pad onto it. Under 3 s. Either way round is right: it has no polarity.
8. Solder the other end. Under 3 s.
9. Touch the first end again, so that it flows properly.
10. Do the same at TH2, TH3, TH4 and TH5.

**Check:** under the magnifier each part lies flat, has a smooth fillet at both ends, and no solder reaches the small via 1.6 mm away.
**If it's wrong:** a part stands up on one end: flux it, heat both ends in turn and press it down. A part is lost or cracked: 15 were bought, 5 go here and 5 on the simulator, so you have 5 spares. <!-- src: parts.csv NTC 15; ⚠️ 320 °C is not checked against Murata's sheet -->
**Stop if:** a pad lifts or the film blisters. Don't use this flex in the pack: of the five, one is for the pack, one for the simulator, one for practice, so two are spare. <!-- src: parts.csv FLEX 5 -->

![Site TH1 with the thermistor in place, the CUT mark and the pads that stay empty](fig/flex_th1.png)

### 7.2 Check the pack flex
*README 1 · 20 min · live: nothing*

**Why:** once the module is in the shell you can't get at these joints.

**Tools:** multimeter, a thermometer for the room, the pack flex (from 7.1).

1. Write down the room temperature.
2. Measure across TH1 to TH5, one probe on each end.
3. Press gently beside each part with a wooden stick while you measure.
4. Measure from either end of TH1 to the ring T1.
5. Find the plug end of the tail. "PIN 1 CELL4" is at one edge, "PIN 12 GND" at the other.
6. Measure each cell wire from its contact on the tail to its ring: contact 1 to T5, 2 to T4, 3 to T3, 4 to T2, 5 to T1. <!-- src: bms netlist J201 pins 1 to 5 = CELL4 to CELL0; flex tab labels -->

| Check | Limit | Reading |
|---|---|---|
| TH1, TH2, TH3, TH4, TH5 | value for your room in the table below, ± 5 % ⚠️ my limit | ____ ____ ____ ____ ____ |
| Pressing beside each part | reading doesn't jump | ____ |
| TH1 to ring T1 | above 1 MΩ | ____ |
| Contacts 1 to 5 to their rings | under 1 Ω each | ____ ____ ____ ____ ____ |

| Room (°C) | 16 | 18 | 20 | 21 | 22 | 24 | 25 | 26 | 28 |
|---|---|---|---|---|---|---|---|---|---|
| Thermistor (kΩ) | 14.2 | 13.1 | 12.1 | 11.7 | 11.2 | 10.4 | 10.0 | 9.6 | 8.9 |
| Voltage on the board, used in 7.29 (V) | 0.99 | 0.94 | 0.89 | 0.86 | 0.84 | 0.79 | 0.77 | 0.75 | 0.70 |

<!-- calc: R = 10 k x exp(3380 (1/T - 1/298.15)); V = 3.3 R/(R + 33 k); B 3380 assumed in flex/hand/README.md; R1303 33 k -->

**If it's wrong:** a thermistor reads open or under 1 kΩ: flux it and solder both ends again. A wire reads open: its thin fuse track is broken; use another flex.
Then wrap Kapton over the bare gold contacts of the tail, both faces. It stays on until the flex is plugged in, in section 12.

### 7.3 Build the cell simulator on a second flex
*bench tool · 60 min, plus 1 to 2 h in the oven · live: nothing*

**Why:** for all bench tests the board has to see four "cells". A spare flex already has the right plug and pinout. Four resistors split the supply voltage into four equal parts. ⚠️ Nobody has tried this yet. <!-- src: bringup.md "Cell simulator" -->

**Have ready**
- [FLEX] ×1 Flex, bare (NextPCB)
- [NTC] ×5 Thermistor 10 k (DigiKey)
- [R1K] ×4 Resistor 1 kΩ (DigiKey). Ten were bought: 4 go here, 5 into the bench bank of 7.23a, and the tenth is a loose helper for several steps
- Two wires, red and black, about 300 mm each

**Tools:** as in 7.1.

1. Write "SIMULATOR" on this flex in large letters. It must never end up in the pack.
2. Bake it as in 7.1.
3. Solder thermistors at **TH1, TH3, TH4 and TH5**. Leave **TH2 empty** for now: step 7.23 needs one missing thermistor. It must be TH1, TH2 or TH3, because only those three go to the protection chip. <!-- netlist: NTC1 TS1, NTC2 TS3, NTC3 DFETOFF; NTC4/5 to ESP32 only --> Instead, solder a **thin wire, about 100 mm, to each of TH2's two pads**. Step 7.23 clips test resistors to them. The two bare ends must not touch each other.
4. Solder one 1 kΩ resistor from ring T1 to ring T2, one from T2 to T3, one from T3 to T4, one from T4 to T5.
5. Solder the black wire to ring T1 and the red wire to ring T5.
6. Tape the whole flex to a piece of cardboard, tail hanging free, so that no ring touches anything.

**Check:** black wire to red wire 4.0 kΩ. T1 to T2, T3, T4: 1.0, 2.0, 3.0 kΩ. All ± 2 %. TH1, TH3, TH4 and TH5 as in 7.2. Contacts 1 to 5 to their rings under 1 Ω each.
**If it's wrong:** one step of the ladder reads 0: a resistor is shorted to its neighbour. Reads open: a dry joint on a ring; the ring takes heat, so hold the iron there longer than on a thermistor.

![The simulator: second flex on cardboard, four resistors from ring to ring, red wire on T5, black on T1](fig/simulator.png)

---

# Part B: the LED board

### 7.3a LED board as delivered: does every pixel work?
*bench · 40 min ⚠️ · live: 5 V on the LED board · possible as soon as the board is there, before J1 and F1*

**Why:** found now, a dead pixel is the board maker's to put right. An ordinary microcontroller can make the data signal, so this needs neither the BMS board nor a DigiKey part. **The first board passed on 28 December:** ESP32-C6, 4.5 V, all colours right, and the white dot ran down the whole board. The second one hasn't been powered yet: do this step with it. <!-- src: lanes/pcb/led/test/README.md; pcb 2354, 2428 (Chris's test, about 17:05) -->

**Have ready**
- The LED board with pixels that hasn't been tested yet
- An Arduino Uno or Nano, or an ESP32 board. An Uno or Nano gives a 5 V signal. An ESP32 gives 3.3 V: set the supply to **4.5 V** for it, as in the test that passed <!-- a pixel may need 0.7 VDD: 3.5 V at 5.0 V, 3.15 V at 4.5 V -->

**Tools:** a 5 V supply for 1 A or more, best one with a current limit; multimeter, three thin wires, iron, solder braid.

1. Have ops load the test program onto the microcontroller. Then unplug it.
2. Board on a soft cloth, pixels down, connector corner at the top right, as in the picture. Tack on three wires: **+5 V to the hole marked 1, data to the hole marked 2, ground to F1's pad farther from J1.** Holes 3 and 4 lead nowhere while F1 is missing. <!-- led.kicad_pcb: J1.1 +5V, J1.2 DATA_IN, J1.3 and .4 and F1.1 GND_IN, F1.2 GND -->
3. Ohms from the +5 V wire to the ground wire: not a short: ____. The reading may climb while capacitors charge.
4. Data wire to **D6** on an Uno or Nano, to **GPIO 2** on an ESP32-C6, to **GPIO 4** on an older ESP32. Ground wire to the supply's − **and** to the microcontroller's GND. +5 V wire to the supply's +.
   **Then measure from the microcontroller's GND pin to F1's pad farther from J1: under 1 Ω: ____.** A dead ground jumper made the first board look half broken: wrong colours, and dark from about pixel 250 on.
5. Turn the board over, pixels up, with nothing metal under it. Supply at **5.0 V for an Uno or Nano, 4.5 V for an ESP32, limit 1 A**. Switch the supply on first, then the microcontroller. **F1 isn't there, so only the supply limits the current.**
6. Watch it repeat: all dark, all red, all green, all blue, 2 s each. Then one white dot runs along the whole chain, from pixel 1 at the top right to pixel 617. Film it: that is your proof for the maker.
7. Microcontroller off first, then the supply. Take the wires off, and clear holes 1 and 2 with braid for J1.

| Check | Limit | Reading |
|---|---|---|
| Current, all dark | 0.3 to 0.6 A, calculated ⚠️ | ____ |
| Current, in one colour | about 0.1 A more | ____ |
| Red, green, blue | every pixel, the right colour | ____ ____ ____ |
| White dot | reaches pixel 617 | ____ |

**If it's wrong:** first swap the ground wire and measure it again, whatever the fault looks like. Nothing lights: check the data pin too. With a good ground, everything is dark or wrong from the same pixel on in every run: that pixel or the one before it is bad. Photograph it, write down where it is, and don't repair it: tell the pcb agent. Wrong colours all over with an ESP32 and a good ground: check that the supply is at 4.5 V, not 5.0 V.
**Stop if:** it draws over 1 A or anything gets hot. Supply off.

![Back of the LED board, connector corner: +5 V to hole 1, data to hole 2, ground to F1's far pad](fig/led_test_wiring.png)

### 7.4 Solder J1 and F1 on the back
*README 3 · 20 min · live: nothing*

**Why:** the maker leaves these two off. F1 is the last protection of the pack against a short on this board, so its joints matter.

**Have ready**
- One of the two front LED boards that came with their pixels fitted (NextPCB; step 11.5 counts it). The other one is the spare
- [H205] ×1 Header 4-way 0039300040 (DigiKey), for J1
- [LEDF1] ×1 Fuse 0680H5000-05 (DigiKey), for F1

**Tools:** iron, flux, solder, Kapton, multimeter, soft cloth.

1. Lay the board on a soft cloth, pixels down. Don't press on it. Both parts go on the bare back, at the top corner. <!-- src: led revc fab-notes.md line 13 -->
2. F1: put solder on one of its two pads, slide the fuse in, then solder the other end. It has no polarity.
3. J1: push the header in until it sits flat, plastic body on the bare back. Right way round: its peg goes into the large hole beside pins 1 and 2, and the opening faces off the board edge. The pads are all round; the numbers 1 to 4 are printed beside them, with a small triangle at pin 1. ⚠️ I haven't seen the real board: compare with the picture.
4. Solder one pin, check that it still sits flat, then solder the other three.

**Check:** F1 end to end under 1 Ω. J1 pin 3 to pin 4 under 1 Ω: both are ground. <!-- led netlist: GND_IN = F1.1, J1.3, J1.4 -->
**If it's wrong:** F1 reads open: solder its ends again. It is the only one bought, so don't cook it: under 3 s an end. J1 the wrong way round: the C08 plug wouldn't line up. Take it off before you power anything.

The picture in 7.3a shows this corner, with the printed numbers and F1's two pads.

### 7.5 LED board: check it cold, then power it dark
*bench · 25 min · live: 5 V on the LED board*

**Why:** 617 pixels in one chain. A short or swapped pins must show up on a current-limited supply, not on the BMS board.

**Have ready**
- The LED board (from 7.4)
- The tenth 1 kΩ resistor, borrowed from its bag

**Tools:** bench supply, 0 to 15 V, up to 5 A, with adjustable current limit (section 3), multimeter, four thin wires.

1. Right way round: the numbers 1 to 4 are printed beside J1's pads. Ohms, nothing connected: J1 pin 1 to pin 3. The reading may climb while capacitors charge.
2. Ohms: F1's end next to J1's ground to J1 pin 3, under 1 Ω. F1's other end to the ground pad of the last pixel's capacitor, under 1 Ω. The fuse sits in the ground side.
3. Supply off. Set it to **5.0 V, limit 2.5 A**. <!-- src: led/design/bringup.md step 3 -->
4. Connect + to J1 pin 1 and − to J1 pin 3. Connect J1 pin 2 (data) through the 1 kΩ to J1 pin 4.
5. Read the four connections aloud once more: 1 is +, 2 is data, 3 and 4 are ground.
6. Switch on. All pixels stay dark.
7. Read the current. Then measure volts across the capacitor beside the last pixel, number 617, in the far bottom corner.
8. Switch off.

| Check | Limit | Reading |
|---|---|---|
| J1 pin 1 to 3, cold | not a short | ____ |
| Pixels | all dark | ____ |
| Current | about 0.3 to 0.6 A, never above 0.8 A | ____ |
| Volts at the last pixel | 4.5 V or more | ____ |

<!-- src: led/design/bringup.md steps 1 to 3 -->
**If it's wrong:** no current at all: F1 or J1 has a dry joint. Volts low at the last pixel: touch up J1 and F1 and measure again.
**Stop if:** any pixel lights, or it draws more than 0.8 A. Switch off and write down which pixel.

**Chain and colours** are tested in 7.3a. If you skipped it, do it now with the same program: +5 V on J1 pin 1, data on pin 2, ground on pin 3. The heat test is done with the pack firmware in 7.40.

---

# Part C: solder the BMS board

Work on a grounded mat with a wrist strap (not ordered yet). Q1101 and Q1102 withstand 2 kV of static at most. <!-- src: hand-fit-digikey notes; SZNUD3124 HBM 2 kV -->

### 7.6 Relay K1101, with the iron, before anything else
*README 0a · 60 min, practice included ⚠️ (a guess) · live: 5 V from the supply on the loose relay, for a moment*

**Why:** the relay's feet end level with the side of its body, and only 0.40 mm of each pad shows. A fine tip can stand on that strip and touch the end of the foot. The relay goes first, while there is still room for the iron around it. Without it the inverter always counts as "on", and the pack can never finish its precharge. ⚠️ The method was reviewed from the drawings. Nobody has tried it on a board yet, so practise first. <!-- src: inverter-remote.md "Fitting K1101 by hand"; bringup.md 0a; pcb 2743 -->

**Have ready**
- [BMS] ×1 BMS board rev C1 (PCBWay), the one marked A
- [K1101] ×1 Relay KEMET EE2-5TNUH-L (DigiKey)
- Board B and a second relay, for practice. The third relay is the spare

**Tools:** iron at 350 °C with a 1 to 1.5 mm chisel tip, thin solder, desoldering wick, flux pen, isopropyl alcohol, tweezers, 10× magnifier, bench supply, two test clips, multimeter.

⚠️ **No Kapton and nothing with silicone near this relay.** Silicone vapour can make its contacts fail, and most Kapton tape has silicone glue. <!-- src: KEMET EE2 p. 18, via pcb -->

1. **Practise first** on board B with the second relay: lines 2 to 9. Then pry that relay off and look at the feet and pads. **Pass:** solder has wetted the full length of every foot. If it hasn't, stop before board A and tell the pcb agent.
2. **Set the loose relay to its rest state.** Supply 5 V, limit 100 mA. Touch + to pin 1 and − to pin 12 for a moment, then + to pin 6 and − to pin 7. It clicks each time. Finish with 6 and 7. Right way round matters: the coils have a polarity. <!-- 5 V / 178 ohm = 28 mA -->
3. Find K1101's place: far side, left of the middle, ten pads in two rows of five. **Pin 1 is the far left pad.** <!-- pos.py: K1101 (60.0, 32.1), pin 1 (56.9, 38.4) -->
4. The pads already carry solder. Take it off with wick until all ten are flat. Clean them, then flux them.
5. Place the relay. It has a **bar printed across one end**, the end with pins 1 and 12. That end points to the **far edge** of the board. <!-- src: KEMET R7002 p. 3 direction mark; bms.kicad_pcb pads 1 and 12 at y 126.7, far side --> The same width of pad must show on both sides. Turned round, one foot on each side has no pad under it. **No coil reading catches a turned relay,** so look now, take a photo and compare it with the picture. <!-- 180 deg swaps pins 1/12 with 7/6: both coil readings unchanged -->
6. Tack pin 1 and pin 7. Is it flat and centred? If not, heat the joint again and move the relay. Never bend a foot.
7. Solder the other eight, changing sides each time, **pin 9 last**: it sits on the ground copper and heats slowest. Tip on the pad and the end of the foot, not on the plastic, then feed a little solder. **3 s at most for each.** If it hasn't flowed, let it cool and try again. <!-- 350 C and 3 s: KEMET's limit for the through-hole EC2, borrowed; none given for the EE2 -->
8. Solder pin 1 and pin 7 once more.
9. Let it cool. Clean with alcohol. No ultrasonic bath.

**Check:** count each row from pin 1: the left row toward you is 1, 3, 4, 5, 6; the right row toward you is 12, 10, 9, 8, 7. <!-- pos.py --> **Put the probes on the pads, not on the feet.** Then a bad joint shows.

| Check | Limit | Reading |
|---|---|---|
| Pin 1 to pin 12 (set coil) | 160 to 196 Ω at 20 °C | ____ |
| Pin 6 to pin 7 (reset coil) | 160 to 196 Ω at 20 °C | ____ |
| Pin 3 to 4, and pin 9 to 10 | closed | ____ ____ |
| Pin 4 to 5, and pin 8 to 9 | open | ____ ____ |
| Pin 5 to 6, and pin 7 to 8 | no short | ____ ____ |
| Pins 3, 4 and 5, each to +5V and to GND | no short | ____ |
| Pins 7 and 12, each to GND | no short | ____ |
| All ten feet, seen from the side under the magnifier | solder runs up the end of the foot; body flat | ____ |

<!-- src: 178 ohm ± 10 %, bringup.md 0a -->
**Do these checks now.** Once Q1101 and Q1102 are on, the coils can't be measured cleanly. **Pins 5 and 8 aren't proven yet:** in this state nothing runs through them. 7.34 does that.
**If it's wrong:** a coil, or 3 to 4, or 9 to 10 reads open: flux those feet and heat them again. If both contact rows of the table read exactly the other way round, the relay has flipped, and the joints aren't the cause: a knock can do that. Relay turned round: tell the pcb agent before you take it off. You have one spare.
**If the practice fails:** the other way is a borrowed hot-air station, at most 240 °C at the feet and at most 70 s above 220 °C. The heat gun can't do it: its temperature and airflow can't be controlled. <!-- src: inverter-remote.md -->

![K1101: pin 1 on the board and on the relay, with the ten pads numbered](fig/k1101_pin1.png)

### 7.7 Q1101, Q1102, Q1001 and Q1002
*README 0a · 25 min · live: nothing*

**Why:** these four look the same and aren't. The relay drivers have the coil's clamp built in. In the wrong place the relay kick kills the other type.

**Have ready**
- [Q1101] ×2 Relay driver SZNUD3124LT1G, top mark **JW6** (DigiKey), for Q1101 and Q1102
- [Q1001] ×2 MOSFET DMN61D8L-7, top mark **1D8** (DigiKey), for Q1001 and Q1002

**Tools:** iron with fine tip, flux, tweezers, magnifier, wrist strap.

1. Open only the JW6 bag. Read the mark under the magnifier.
2. Q1101 and Q1102 are just right of the relay, Q1101 the farther one. Right way round: a three-legged part fits its pads only one way, single leg on the single pad.
3. Put solder on one pad, tack the part, solder the other two legs, then touch the first one again.
4. Put the JW6 bag away. **Now** open the 1D8 bag.
5. Q1001 and Q1002 are left of the relay, Q1001 the farther one. Solder them the same way, same way round.

**Check:** read all four marks once more: right of the relay JW6 and JW6, left of it 1D8 and 1D8. No solder bridge between legs.
**If it's wrong:** a part is swapped: heat all three legs with a blob of solder, lift it off, clean the pads, fit a new one. You have two spares of each kind.

![The four small parts round K1101, with their top marks](fig/q_marks.png)

### 7.8 The seven headers
*README 0a · 50 min · live: nothing*

**Why:** they come after the small parts, because their plastic would shade them from the iron.

**Have ready**
- [H202] ×1 Header 8-way (DigiKey), for J202
- [H203] ×2 Header 6-way (DigiKey), for J203 and J206
- [H204] ×3 Header 2-way (DigiKey), for J204, J207 and J208
- [H205] ×1 Header 4-way (DigiKey), for J205

**Tools:** iron with a broad tip, solder, flux, preheater or hot air on low for the ground pins.

1. Sort the headers by size, one on each place. Nothing soldered yet.
2. Push each one in until the nylon pegs snap and it lies flat. Right way round: the opening faces off the board edge and the latch bar is on top. <!-- src: layout-guidelines.md line 203 -->
3. Turn the board over on something soft that holds the headers in.
4. Solder one pin of each header. Turn it back and check that all are flat and square. Now you can still move them.
5. Solder all other pins.
6. J202 pin 5 and J203 pin 2 sit in solid copper. Warm the board around them first, then use the broad tip until solder shows on the other face. <!-- src: bms-loose.csv -->

**Check:** pin 1 has the square pad on each header. Every pin has a full cone and no bridge to its neighbour. Continuity under 1 Ω: J202 pin 5 to J203 pin 6 (both ground).
**If it's wrong:** a header sits crooked: reheat its pins one after the other while pushing. A header has to come off: cut it apart and take the pins out one at a time. There are no spare headers, so a cut one means a new order. Right way round is caught in 7.10: turned by 180°, the plug's latch has nothing to click onto.
**Remember:** each header is good for 30 matings. <!-- src: connectors.md, Molex -->

### 7.9 Fuse clips and fuses
*README 0a · 20 min · live: nothing*

**Why:** F201 protects the board's supply from the pack. F202 sits in the precharge path. Swapped, F201's 2 A fuse blows for no reason and F202's 5 A one protects too late.

**Have ready**
- [CLIP] ×4 Fuse clip Keystone 3517 (DigiKey)
- [F201] ×1 Fuse 5 A, 5 × 20 mm, Schurter 0001.2511 (DigiKey)
- [F202] ×1 Fuse 2 A, 5 × 20 mm, Schurter 0001.2507 (DigiKey)

**Tools:** iron with broad tip, solder, multimeter.

1. The two fuse places lie at the right of the board, from left to right, F201 nearer to you.
2. Put in the clips. Right way round: the small end stops point **outward**, away from the other clip of the pair. Turned inward they block the fuse. <!-- src: fab-notes.md -->
3. Rest a spare fuse in each pair, so that both clips line up. Solder one leg of each clip.
4. Take the fuse out. Solder the other legs. Warm the board first at F201's right clip: it sits in solid copper.
5. Let it cool. Read the marking on the metal cap: **F201 is the 5 A one, F202 the 2 A one.** Push them in. Never solder a fuse.

**Check:** each fuse is gripped at both ends and doesn't turn freely. J203 pin 2 to test pad TP301 under 1 Ω: that goes through F201. J203 pin 4 to TP901 under 1 Ω: through F202. <!-- netlist: J203.2 B+ before F201, TP301 +BATT; J203.4 LOAD+, TP901 LOAD_P -->
**If it's wrong:** reads open: take the fuse out and measure it alone. Fuse good: bend the clip slightly together. There are two spare fuses of each rating.

![Fuse clips with their end stops outward](fig/fuse_clips.png)

### 7.10 Mark every plug, then see which wrong headers they fit
*bring-up step 0b · 25 min · live: nothing*

**Why:** the small plugs fit each other's headers, and a few wrong pairs destroy something. Only your labels tell them apart. This comes before any power, and the marks stay on for good.

**Tools:** labels, marker. Bring every cable that has arrived; repeat for the rest when they come.

1. Put a label on each plug with the number of its header: C01 J202, C02 J203, C04 J204, C08 J205, C05 J206, C06 J207, C07 J208. Already marked in 6.23b: compare.
2. Right way round, for every plug: latch side up, toward the latch bar on the header, straight in. It must click.
3. Nothing powered. Try the 2-way plugs gently in J203, J205, J206 and J202. Try C08's plug in J203, J206 and J202. Try the 6-way plugs in J202, and in each other's header. Don't force anything.
4. Try each 2-way plug in the other two 2-way headers. They will fit and click: only your label protects you there.
5. Tick the table of wrong pairs with what the real parts let you do.

| Wrong pair | What it would do with power on | Fits? |
|---|---|---|
| **J208 button in J204** | pressing the button shorts the supply or the pack through fuse F201 and the coil transistors: **board damage** | ____ |
| **J207 inverter in J204** | up to 14.6 V on the inverter's remote pins: **possible inverter damage** ⚠️ | ____ |
| **J207 in J206**, at the pin 1 end | supply + on one of the inverter's remote pins: **possible inverter damage** ⚠️ | ____ |
| **J206 relay in J202** | the charger's voltage reaches the shunt's interface chip U701: **board damage** | ____ |
| **J203 supply in J202** | harmless while the output is dead; with a live output it kills U701 and the protection chip | ____ |
| J204 coil in J205 or J202, at the pin 1 end | 5 V on the contactor's coil. That it closes on its own isn't excluded ⚠️ | ____ |
| J205 LED in J206 | supply + on the LED board's 5 V wire: avoid ⚠️ | ____ |
| J208 in J205 or J202 | the button shorts the 5 V rail; the board may reset | ____ |
| J205 in J202 | LEDs without their current limit, no shunt reading | ____ |
| J207 in J208, J205 or J202 | up to 5 V on the remote pins, effect unknown ⚠️ | ____ |
| J204 in J208 or J207 | the contactor can't close; harmless | ____ |
| J203 in J206, J206 in J203 | the board stays off, or the relay can't close; harmless | ____ |

<!-- src: connector-pinout-check.md section 4, from Molex drawings, not yet tried with the parts -->
C08 is the same at both ends: either end may go to J205. J201, the flex connector, is of a different kind; no plug fits it. <!-- src: cable sheet C08 wired pin for pin; J201 = FH12 12-way 0.5 mm -->

**The order that makes the bad pairs impossible:** C04 goes into J204 before C07 comes near the board, on the bench too, and it stays there. Set the supply's current limit before you switch on. The two-way plugs go in one at a time. <!-- src: pin-check-AH.md section 1, "On the bench" --> Read plug and header aloud each time.

**Check:** every plug carries its number, and each one latches with a click in its own header.
**If it's wrong:** a plug doesn't enter its own header: look into both for a bent pin before pushing harder. A smaller plug seats in a bigger header: write that on the label, "not in J…".

![The headers with their latch side, and one plug entering the right way round](fig/header_orientation.png)

### 7.11 Cut every tail on the underside to 0.7 mm
*README 0a · 30 min · live: nothing*

**Why:** in the pack the inverter's earthed cover is 8.0 mm under this board, and our rule is 7 mm between pack copper and earthed metal. With 0.7 mm tails 7.3 mm is left. Uncut tails would leave only 5.2 mm. Once the board is on its posts you can't get at them. <!-- src: fab-notes.md "Hand-soldering at home" -->

**Tools:** the cutting edge on your wire stripper, or nail clippers (scissors won't cut these pins). If neither gets down to 0.7 mm, a flush cutter does, CAD 7.95 at KMS. Iron, a 0.7 mm gauge (not ordered yet; a strip of 0.7 mm sheet, checked with the caliper, will do), safety glasses.

1. Glasses on. Turn the board over.
2. Cut every metal tail: all header pins, all clip legs and the two wires of the big resistor R911. The nylon pegs may stay.
3. Touch each cut joint again with the iron. Cutting can crack a joint, and this heals it.
4. Lay the gauge beside each joint. Nothing may stand higher, **solder cone included**.
5. Brush the board. Look for cut ends between the parts.

**Check:** a straight edge resting on two 0.7 mm strips slides over the whole underside without touching a joint.
**If it's wrong:** a cone is too high: take some solder off with braid.

![Underside before and after: header tails cut to 0.7 mm](fig/tails.png)

### 7.12 Gate: inspect and measure before the first power
*bring-up step 0 · 30 min · live: nothing*

**Why:** a short found with a meter costs nothing. Found with the supply, it costs the board.

**Tools:** magnifier, multimeter. The pack flex isn't needed.

1. Compare the direction of every diode with the picture: D301, D302, D303, D902, D1201 (two ends, bar on one side), D802, D1002 (small, bar), D401, D402, D404, D801, D1001 (three legs). <!-- src: fab-notes.md line 36 -->
2. Find the pin 1 dot of U401 (the big square one at the left) and of U301. Compare with the picture.
3. Look along the legs of U401, U501 (the ESP32 module) and U301 for solder bridges.
4. J201: lift its lever with the pad of your thumb or index finger, not a nail, and close it again. It moves freely. No tools.
5. Look at both fuses once more: 5 A in F201, 2 A in F202, each held at both ends. They stay in. Measure ohms. Black probe on test pad **TP304 (GND)**, red probe as in the table. Wait until the reading stands still.

| Red probe on | Limit | Reading |
|---|---|---|
| TP301 (B+) | above 1 kΩ, expect megohms | ____ |
| TP302 (+5V) | above 1 kΩ | ____ |
| TP303 (+3V3) | above 1 kΩ | ____ |
| TP901 (LOAD+) | above 1 kΩ | ____ |
| C415, left end (REG2) | above 1 kΩ | ____ |
| Metal ring of the hole H201 (chassis), near left corner | above 1 kΩ | ____ |

Then the chassis ring H201 against TP301, TP302, TP303 and TP901: each above 1 kΩ: ____ ____ ____ ____ <!-- src: bringup.md step 0; C415.1 (31.8, 44.3) is REG2, .2 GND -->

**Any box outside its limit: stop, and don't power the board.** Look for a solder bridge at the parts you soldered yourself first. If one of the maker's diodes is the wrong way round, photograph it: that board goes back or gets repaired before power.

The five test pads TP301, TP302, TP303, TP304 and TP901 lie in one row along the near edge, right of the middle, in this order.

![Diode directions and pin 1 marks to compare against](fig/bms_polarity.png)

R_BLEED, the 100 kΩ resistor across TP304 and TP901, isn't fitted yet. It goes on in 7.39, because its value is only confirmed there.

---

# Part D: firmware

### 7.13 Set up the server's USB port
*bring-up step 3 · 20 min · live: nothing*

**Why:** the board plugs straight into your home server's own USB port. The images are built, checked and sent from there, so there is no copying to a laptop and no second set of tools. <!-- src: ops's decision, 24 Dec -->

**Tools:** a USB-C **data** cable that reaches from the server to the bench (many only charge; not ordered yet), any 5 V USB charger.

1. Put the bench close enough to the server for the cable. The console window opens on the server's desktop, so you need to see that screen and reach its keyboard.
2. Tell ops, the agent that runs the server, that the board is ready to be plugged in. It opens two things: the port, and the console window.
3. Fill in this box together with ops before you go on.

| To be filled in by ops, not yet tried ⚠️ | |
|---|---|
| Which USB port on the server | ____ |
| How the board shows up when it's plugged in | ____ |
| The command that sends an image to the board | ____ |
| The command that reads it back and compares | ____ |
| How to open the console window | ____ |

**The server's USB port is joined to mains earth.** So the board's ground, the supply's − and the server's case are one piece of metal from now on. Never let supply + touch the server's case or the shell of the USB plug: that is a short through the cable. ⚠️ Assumed, as in any desktop machine with an earthed plug; check it with the meter: server's case to USB shell, under 1 Ω: ____

**Check:** no line in the box is empty. No port is needed before 7.16: a USB charger does for that one.
**If it's wrong:** the server doesn't see the board in 7.17: another cable first, then ops.

### 7.14 Gate: are the images ready?
*bring-up step 3 · 10 min · live: nothing*

**Why so many:** the first can test everything but can't burn the protection chip's permanent memory. The second can, and is used for one evening only. The third runs in the pack. The others crash or hang on purpose, so that you can measure how fast the outputs drop. None of them has ever run on a real board ⚠️.

| Image | For | Can write the permanent memory | Drives the contactor in the pack |
|---|---|---|---|
| **bench** | 7.17 to 7.21 and 7.27 to 7.38a | no | **never** |
| **reset test** | 7.31a and one line of 7.32 | no | **never** |
| **OTP** | 7.22 to 7.26 | **yes** | **never** |
| **hang, hangint, hangpre** | 7.39a only | no | **never** |
| **pack** | from 7.38a on | no | only after the firmware agent has released it |

<!-- src: bringup-fw.md rule 5 and its to-do list 1 and 2; Kconfig BMS_CORE_BENCH; firmware agent, 24 Dec -->

Only one chip gets an image: the processor, an ESP32-S3. The protection chip, a BQ76952, gets a list of settings, once.

**All the images exist since 25 December,** except a released pack image. They have been reviewed and tested on a computer only ⚠️. <!-- pcb 2187; firmware baa53773; ops builds with mkbuild.sh bu, buotp, rt, hang, hangint, hangpre, pack; K1101=1 in front once the relay is fitted; HWD=1 in front of every build for a board with list 7.4 -->

**Tell ops two things about your board before each image:** is the small relay K1101 fitted (yes, from 7.6 on), and which settings mark does the board carry: none yet, `7.3` or `7.4` (from 7.26).

**Then read the first lines on the console, before anything else.** They name what is in the image:

| Image | Writer for the permanent memory | K1101 | Settings list |
|---|---|---|---|
| Bench, reset test, hang images | not in it | fitted | matches the mark. No mark yet: `normal, no host watchdog, 42 registers` |
| First OTP image | in it | fitted | `normal, no host watchdog, 42 registers` |
| Second OTP image, only if the watchdog trial in 7.23 passed | in it | fitted | `WITH HOST WATCHDOG 2 s, 43 registers` |
| Any image, once the board is marked `7.4` | as above | fitted | `WITH HOST WATCHDOG 2 s, 43 registers` |

**45 and 46 instead of 42 and 43** if 7.23, line 1, found the temperature error and the three settings for it were added. <!-- pcb 2201 -->

An image with the wrong list reports `E_OTP` and switches nothing. <!-- src: bringup.md, Firmware paragraph -->

| Ask ops | Must be | Answer |
|---|---|---|
| Folder names of the images | not alike | ____ |
| Built from the reviewed version, or a later reviewed one | yes | ____ |

**Any answer that isn't as in the table: stop, and don't send that image.** You can go on with 7.15 and 7.16 meanwhile.

---

# Part E: bench bring-up

**The order is not the numbers' order.** Bring-up step 9a comes before 9: the board must prove that it notices a wrong setting before the setting is burned in. Step 1 needs C02 and steps 2 to 5 only USB, so if C02 isn't here yet, start at 7.16 and do 7.15 as soon as it is. <!-- src: bringup.md table; ordering of USB-only steps is this plan's choice --> Steps 21a and 21b need the pack image and therefore come at the end, in 7.38a and 7.39.

**The rules for every step**
- Supply off and USB out before any plug moves. Only J208 may be moved live.
- Only resistors as loads. The real contactor comes once, in 7.32. No cell, no pack, no inverter.
- Write the reading and the date beside each limit.
- A reading outside its limit: stop there. Don't go on to the next step.
- Watch the supply's current display when you switch on. If it sits at the limit, switch off.

**How the supply is connected, from 7.15 on.** C02 is the cable with three rings. Its plug goes in J203.

| C02 wire | Length | Goes to |
|---|---|---|
| red, B+ | 162 mm | supply **+** |
| black, GND | 380 mm | supply **−** |
| orange, LOAD+ | 150 mm | nothing; wrap its ring in Kapton |

<!-- src: lanes/pcb/cables/make_sheets.py C02, rev AH -->
From 7.22 on the simulator's red wire joins supply + and its black wire supply −, at the same clips. Red ring to + and black ring to −: say it aloud each time. Swapped, the board can die.

**The supply's current limit** follows the step, so that a fault trips the supply before it burns the board:

| Step | Limit | Because |
|---|---|---|
| 7.15 | 50 mA | asleep, it draws almost nothing |
| 7.20 to 7.37 | 500 mA | awake, it draws under 150 mA |
| each time the 12 Ω is plugged in | 2 A | it draws 1.1 A |
| 7.30, 7.31, 7.39 | 3 A | the precharge peaks at 1.4 A |
| 7.32 with the real contactor | 5 A, the most yours gives | the coil pulls 3.9 A for a moment, 5.2 A at worst |

<!-- src: bringup.md "Supply limit" -->

**What runs on USB alone:** the processor and its 3.3 V supply. Everything else is dead: the protection chip, the 5 V rail, the LED rail and every output. So with USB alone you can send an image and use the console, but nothing can switch. <!-- src: usb-c.md section 4; bringup.md steps 2 and 4 -->

### 7.15 Bring-up step 1: is it really asleep?
*15 min · live: 12 V between C02's red and black ring · needs C02*

**Why:** the first touch of 12 V, at a current too small to burn anything. The pack will also spend most of its life in this state.

1. Supply off, set to **12.0 V, limit 50 mA**. USB out. J203 plugged, nothing else.
2. Connect the red ring to + and the black ring to −. Switch on. Don't touch the button pads.
3. Black probe on TP304. Red probe on TP301, then TP302, then TP403.

| Check | Limit | Reading |
|---|---|---|
| Supply current | under 1 mA | ____ |
| TP301 (B+) | 12.0 V | ____ |
| TP401 (BAT), after fuse F201 | about 11.3 V | ____ |
| TP302 (+5V) | 0 V | ____ |
| TP403 (REG1), far left corner | 0 V ⚠️ | ____ |

**If it's wrong:** BAT reads 0 V: F201 is blown or not gripped by its clips. +5V and REG1 are up: something woke the chip. Switch off for 10 s and try again without touching the board. More than 1 mA while asleep: look at D301, D902 and the area round U401. <!-- src: bringup.md step 1 -->
**Stop if:** the supply runs into its 50 mA limit.

**Never** connect anything that drives TP403.

### 7.16 Bring-up step 2: USB only, does current leak backward?
*20 min · live: 5 V from USB · no vendor cable*

**Why:** USB must feed only the processor. If it crept into the 5 V rail or the pack side, it could switch on an output with the pack asleep.

1. Supply off and disconnected. All plugs out.
2. Plug in USB-C; a USB charger will do here. Black probe on TP304.
3. Measure in the order of the table. The gate points are small: rest the hand, use a sharp probe, and find each one on the picture first.

| Red probe on | Limit | Reading |
|---|---|---|
| TP303 (+3V3) | 3.20 to 3.40 V | ____ |
| D303, end without the bar (VBUS) | write it down | ____ |
| D303, end with the bar (V_LDO) | at most 0.50 V below VBUS | ____ |
| TP302 (+5V) | under 0.3 V | ____ |
| TP301 (B+) | under 0.1 V | ____ |
| D1201, end with the bar (LED rail) | about 0 V | ____ |
| Q801 and Q802, gate pad (contactor transistors) | under 0.1 V each | ____ ____ |
| Q1001 and Q1002, gate leg (relay transistors) | under 0.1 V each | ____ ____ |

<!-- src: bringup.md step 2; the design limit is V_LDO ≥ 3.9 V at a 4.40 V source, so ≤ 0.50 V drop (derived, no adjustable USB source ordered). Q801.4 (180.3, 42.3), Q802.4 (180.3, 47.7), Q1001.1 (46.6, 39.0), Q1002.1 (46.6, 31.2) -->
**If it's wrong:** no 3.3 V: try another cable first.
**Stop if:** +5V, B+ or a gate is above its limit. That is current flowing backward: unplug, and look at D302 and D303.

### 7.17 Bring-up step 3: program the board from the server
*30 min · live: 5 V from USB · no vendor cable*

**Why now:** on USB alone nothing on the board can switch. If the image is bad, nothing happens.

1. Supply off, all plugs out. Board on the bench, USB into the server's port from 7.13. Right way round: a USB-C plug goes in either way.
2. Ops finds the port and sends the **bench** image, with the command from the box in 7.13. ⚠️ Not yet tried.
3. Ops reads the image back from the board and compares it with the file. **Without "the same" the board isn't programmed.** Answer: ____
4. Open the console window. Unplug USB, wait 5 s, plug it in, open the console again. This proves that the board starts by itself.
5. Type `in` and press Enter.
6. Type `inv 1`.

**Check:** `in` answers with a line that starts `SNS_GV14`. The boot line says `OTP writer in this build: no`. If it scrolled past before the console opened, ops reads it for you. `inv 1` is refused, but **not** with `K1101 not fitted in this build`. <!-- src: bringup.c boot line and BU_C_INV -->
**Type the commands with a space:** `bq id`, although the list prints `bq-id`. A typing mistake answers with `?` and your text, and does nothing.
**If it's wrong:** no port appears: another cable, then the manual way: short TP502 to TP503 with tweezers, touch TP501 to TP503 for a second, let go of TP501, then of TP502. The three pads stand in a column just right of the ESP32: TP501 farthest from you, then TP502, TP503 nearest. Then send again. <!-- TP501 EN, TP502 IO0, TP503 GND -->
`K1101 not fitted in this build`: wrong image. The self-test would skip the inverter relay. Ask ops for the right one.
**Stop if:** the comparison differs twice. Try no further images; the flash memory or the cable is bad.

**Each later change of image** goes the same way: supply off, only USB in, send, read back, compare, read the first console lines as in 7.14.

![Which part of the board is live on USB alone](fig/usb_only.png)

### 7.18 Bring-up step 4: is every output off?
*10 min · live: 5 V from USB · no vendor cable*

**Why:** an enable line that is high at rest would close the contactor as soon as the pack is connected.

1. USB only. Type `in`.
2. Right after `in`, type `bq st`. The protection chip has no power, so this must fail.

**Check:** `GV14_EN_RB 0` and `button 0`. Press nothing. <!-- bringup.c BU_C_IN --> Copy the whole line: ________________
**If it's wrong:** `GV14_EN_RB 1` means that the contactor's enable line is high. Unplug and don't go on.

### 7.19 Bring-up step 5: USB plugged in hard
*10 min · live: 5 V from USB · no vendor cable*

**Why:** plugging in makes a short voltage spike. The limit at the 3.3 V regulator's input is 6 V; the simulation gives 5.17 V. <!-- src: bringup.md step 5 -->

1. Use a USB charger, not the server's port. Plug in and out five times with a short cable, five times with a long one.
2. After each time measure TP303.
3. With a scope: probe on D303's end with the bar, trigger at 4 V, and read the peak.

**Check:** TP303 at 3.20 to 3.40 V every time. Peak under 6 V, or write "peak not measured": ____
**If it's wrong:** 3.3 V is gone after a plug-in: the regulator is dead. Stop.
The design also asks for this at a weak 4.75 V USB source. You have none, so note "not tested at 4.75 V".

### 7.20 Bring-up step 6: first wake from 12 V
*20 min · live: 12 V between C02's red and black ring · needs C02, C04 and C07*

**Why:** the button wakes the protection chip, that switches on 5 V, and 5 V feeds the processor. Five readings show where the chain breaks.

1. Everything off, USB out. Tape over C04's two bare ends, each one alone. Plug in this order: C02 in J203, **C04 in J204**, and only then the button C07 in J208 (all from section 6). C04 carries no load yet; it fills the header where the button would do damage. Leave it in from now on. <!-- src: pin-check-AH.md section 1 -->
2. Supply **12.0 V, limit 500 mA**. Switch on. The current stays under 1 mA.
3. Press the button on C07 briefly.
4. Black probe on TP304, red as in the table.

| Red probe on | Limit | Reading |
|---|---|---|
| TP403 (REG1) | 3.30 to 3.45 V | ____ |
| TP302 (+5V) | 4.9 to 5.1 V | ____ |
| TP303 (+3V3), to 1 mV | 3.28 to 3.35 V | ____ |
| TP401 (BAT) | about 11.3 V | ____ |
| D302, end with the bar (V_LDO) | about 4.6 V | ____ |
| Supply current | under 150 mA | ____ |

<!-- src: bringup.md step 6 -->
5. Store the 3.3 V reading as in 7.38, first row.

**If it's wrong:** nothing wakes: J208 pin 1 to pin 2 must close when you press. If it does, check BAT: no 11.3 V there means that D401 or F201 is open.
**Stop if:** +5V is above 5.1 V or 3.3 V above 3.35 V.

### 7.21 Bring-up step 7: talk to the protection chip
*10 min · live: 12 V on C02, 5 V from USB*

**Why:** every later test relies on this chip's answers, so first it has to say who it is.

1. Supply 12.0 V, 500 mA. Wake with the button. Plug in USB. Open the console.
2. Type `bq id`.

**Check:** `device number = 30357 [30357..30357] PASS` and `(FULLACCESS)`. ⚠️ 30357 is the chip maker's number for this family; nobody has read it on this board yet. <!-- 0x7695; bringup.md step 7 -->
**If it's wrong:** `FAIL`: the console now refuses every other command until a reset. Switch off, wait 5 s, wake it, try once more. It fails again: copy the output and stop; the chip isn't answering reliably.

**After every sleep or power-off you have to type `bq id` again**, and until 7.26 is done also `bq ram`: both are forgotten.

### 7.22 Bring-up step 8, part 1: plug in the simulator and load the settings
*25 min · live: 12.8 V on C02 and on the simulator's red wire*

**Why:** the settings go into the chip's temporary memory first. Only when everything works with them are they burned in.

1. Supply off. Only USB in: have ops send the **OTP** image and read it back, as in 7.17. The boot line must say `OTP writer in this build: YES`. Why already now: the chip must stay powered from the last test before the writing until the writing itself, and changing the image in between would break that. **From here to 7.26 the board can write its permanent memory.** Only `otp write 9236` does it; don't type that before 7.26. <!-- src: bringup.md step 9, bringup-fw.md to-do 2 -->
   Then USB out. Set **12.8 V, limit 500 mA**. That is 3.2 V a cell.
2. Simulator: red wire to supply +, black wire to supply −, at the same clips as C02.
3. J201: lift the lever with the pad of your thumb or index finger, never with a nail. <!-- src: Hirose FH12 catalogue, FPC termination procedure --> Push the tail in squarely until it stops. Right way round: the side printed "THIS SIDE FACES THE BOARD" faces the board, and PIN 1 lies at pin 1. Turn the lever down. Never pull while you close it. <!-- src: flex tail label; connectors.md FH12 bottom contact -->
4. Start a count on paper: J201 is rated for **20 matings**, and each one here costs one. Leave the simulator in from now on. Count: ____
5. Switch on. Wake. USB in. `bq id`, then `bq ram`.
6. Type `bq st`.

**Check:** `simulator check: cells 2-4 rose … simulator`, with each number about 1000 mV and at least 500. Four cells of about 3200 mV. Every settings line ends in `ok`. The last line says `RAM trial: every row read back`. The meter shows 4.5 to 5.5 V at the left end of C415 (REG2) to TP304: ____ <!-- src: bringup-fw.md rule 4, bringup.md step 8 -->
**If it's wrong:** `cells fitted (simulator only)` or `NOT proven`: a ring of the simulator is open; measure the ladder as in 7.3. A line ends in `MISMATCH`: repeat once, then stop.

![J201: lever up, tail in, lever down, with pin 1](fig/j201_lever.png)

### 7.23 Bring-up step 8, part 2: do the protections trip?
*85 min ⚠️ · live: 12.8 V on C02, the simulator and both loads · needs C04 and C05*

**Why:** each protection cuts a hardware signal, not a line of software. DDSG allows the contactor, DCHG the charger relay. You measure the signals themselves.

Where: black probe on TP304. **DDSG** is the left pad of R804 (right half of the board). **DCHG** is the left pad of R1003 (left half, below the relay transistors). Their right pads are ground. "High" is about 5 V, "low" about 0 V. <!-- both switch between REG2 and GND, 100 k to GND -->

1. TH2 is still missing on the simulator, its two wires apart. Read DCHG. It must be **low**: an open thermistor forbids charging. Reading: ____
   **Then: does the chip read temperature right?** The chip maker's own curve suggests that it reads about 3 °C too low. The stop for hot cells, meant for 53 °C, would then act at about 57 °C, and the cells' limit for charging is 55 °C. <!-- bench-checks.md 36; reviews/otp-list-2026-12-25.md M1 -->
   - Have ready: a 10 kΩ, and three loose 1 kΩ. They're free until 7.23a. Two 1 kΩ in series make 2.0 kΩ, three make 3.0 kΩ. Measure each value with the meter before you clip it on.
   - Clip each value in turn between TH2's two wires. Wait 5 s, type `ntc`, and write down **TS3**. It is in tenths of a degree: 226 is 22.6 °C. Ignore PASS and FAIL here: the console assumes 25 °C.

   | On TH2's wires | Measured | TS3 should read | TS3 | DDSG | DCHG |
   |---|---|---|---|---|---|
   | 10 kΩ | ____ kΩ | 226 | ____ | high: ____ | high: ____ |
   | 3.0 kΩ | ____ kΩ | 508 | ____ | doesn't matter | **low:** ____ |
   | 2.0 kΩ | ____ kΩ | 598 | ____ | **low:** ____ | **low:** ____ |
   | 10 kΩ again | | 226 | ____ | high: ____ | high: ____ |

   - **The other two channels, once, with 10 kΩ on TH2:** write down the room temperature: ____ °C. Type `ntc` and that temperature in tenths, so `ntc 215` for 21.5 °C. The last three lines give each channel's error, also in tenths. TS1: ____ DFETOFF: ____. TS3's line doesn't count here, because TH2 is a resistor. Both must be within 10 of TS3's error, which is your reading in the table less what it should be: ____. <!-- bench-checks.md 36; pcb 2216; bringup.c BU_C_NTC -->
   - **All TS3 readings within 10 of the table:** good, go on.
   - **10 to 40 too low:** send the pcb agent the numbers now. Leave TH2's wires on with the 10 kΩ clipped to them, and skip the soldering in line 2. You can finish this step like that, but **stop before 7.24.** Three settings are added, ops sends a new image, and you repeat 7.22 from line 5 and all of 7.23. With the new image every TS3 reading must be within 10 of the table.
   - **Anything else,** or a signal different from the table: stop, and tell the pcb agent.
2. Off. Unplug J201 (one mating). Take the two wires off TH2 and solder the last thermistor there. Check it as in 7.2. Plug J201 in again (one more). Count: ____ Then put both load resistors on, 7.24, lines 1 to 3. Supply limit **2 A**.
3. On, wake, `bq id`, `bq ram`. DDSG ____ and DCHG ____: both **high**.
4. **The watchdog trial, before the other tests.** The protection chip can switch its two signals off by itself when the processor goes silent. The command is `bq hwd`. ⚠️ It has only run on a computer. Type it **after** `bq ram`, never before. It must print 9263 = 02, 92B2 = 2, 9267 = 56 and 926B = E2: ____ <!-- pcb 2055 --> Then join TP501 to TP503 for 10 s and let go. <!-- src: bench-checks.md 23; gv14-driver.md 7a; decided by ops 24 Dec, Chris can overrule -->
   - DDSG and DCHG go low about 2 s after you join them: ____ ____
   - After you let go, both come back. Time: ____ s
   - Neither load gets voltage by itself: ____
   - **Passed or failed: ____.** 7.25 needs it. A failure doesn't stop you here: the pack then needs one small added chip.
   - Then `bq id` and `bq ram`. If the console refuses, switch off and start at line 3, without this trial.
5. **Too much voltage.** Meter on the supply's terminals. Turn it slowly up from 12.8 V until DCHG goes **low**: at ____ V. It should be at 14.4 to 14.8 V. **Never go over 15.0 V,** even if nothing has happened: the board's input clamp starts there. DDSG stays **high** all the time: ____. Back to 12.8 V: DCHG is high again: ____ <!-- bench-checks.md 36 (c); limit 3.643 V a cell -->
6. Turn the supply slowly down to **10.8 V**. That is 2.70 V a cell; the limit is 2.78 V for 2 s. DDSG goes **low** within a few seconds: ____
7. Turn it down to **10.0 V**: 2.50 V a cell; the limit is 2.60 V for 5 s. After about 5 s the board goes dark. TP302 falls to 0 V: ____
8. Supply off, USB out. The board has forgotten the settings now, the watchdog's too. That's right: 7.24 loads the others again.

**Check:** the readings of lines 1, 3, 5, 6 and 7 as written in bold. <!-- limits: bringup.md step 8; the 10.8 V and 10.0 V settings calculated: supply / 4 -->
**If it's wrong:** a protection doesn't trip: copy the output of `bq st` and stop. **Never go on to 7.26.** The list of settings has to be corrected first.
**Normal:** while a protection is active the console answers `ALERT is low` and refuses commands. `bq st` and `ntc` still work.

### 7.23a Build the bench bank
*bench tool · 25 min · live: nothing*

**Why:** in the pack the inverter's empty capacitors hang on the output. The board's precharge test needs something like them, or it fails on a good board. One 4.7 mF capacitor stands in for them. Five resistors in series empty it again after each test: 5 kΩ. A single 1 kΩ would drain it so fast that the test fails too. <!-- src: bringup.md "Bench bank"; bench-checks.md, changed 24 Dec: 11.9 V against P3's 11.8 V with 1 kohm -->

**Have ready**
- [C47] ×1 Capacitor 4.7 mF, 25 V (DigiKey)
- [R1K] ×5 Resistor 1 kΩ (DigiKey)
- The tenth 1 kΩ, with a clip lead at each end: the **quick drain**

1. Solder the five resistors end to end. Ohms over the chain: 4.9 to 5.1 kΩ: ____
2. Solder the chain across the capacitor's two legs. It has no polarity.
3. Solder a red lead to the capacitor's **+** leg and a black lead to its **−** leg. Right way round: **the striped side is −.**
4. Write + and − on it, large. Backward it can burst.
5. Tape over the bare joints.

**Check:** ohms from red to black: it starts low, climbs, and settles near 5 kΩ: ____. The black lead goes to the striped side.
**If it's wrong:** it stays near 0: the legs touch. The capacitor is the only one of its size, so check the stripe twice before the first use.

**How you use it.** Red to C02's **orange** ring, black to C02's **black** ring, connected with the supply off. Before every self-test and every precharge the orange ring must read **under 1 V**: wait a minute, or hold the quick drain across the bank for 15 s. <!-- src: bringup.md; calc 4.7 mF x 0.83 k = 3.9 s, 15 s leaves 0.3 V of 12.8 V -->

![The bench bank: striped side to black, five resistors in series, red to the orange ring](fig/bench_bank.png)

### 7.24 Bring-up step 9a: does it notice a wrong setting?
*50 min · live: 12.8 V on C02, the simulator, both loads and the bench bank · needs C04 and C05 · go straight on to 7.26 afterwards*

**Why:** if the 5 V supply of the gate chips were set wrong in the permanent memory, the firmware must refuse to close the contactor. You try that in temporary memory, while it can still be undone. The bank must be on, or the last test fails on a good board.

**Plan 1 h 30 min without a break.** If the watchdog trial in 7.23 passed, you do this step twice, see 7.25. 7.24, 7.25 and 7.26 run on one power-up. Switched off in between, you start again at line 5.

**Have ready**
- [R12] ×1 Load 12 Ω, 50 W (DigiKey), instead of the contactor coil
- [R91] ×1 Load 91 Ω, 3 W (DigiKey), instead of the relay coil. Two were bought
- Cable C04 (from 7.20), cable C05 (from section 6), the bench bank (from 7.23a)

**Tools:** a metal plate about 100 × 100 mm for the 12 Ω, clip leads, multimeter.

Lines 1 to 3 are already done if you come from 7.23.

1. Off, USB out. Screw the 12 Ω resistor to the metal plate.
2. C04 is already in J204. Take the tape off its two bare ends and clip the 12 Ω between them. Either way round: a resistor has no polarity.
3. Clip the 91 Ω between C05's red and blue push-ons. Insulate the free white end. Plug C05 in J206.
4. Bench bank: red to C02's orange ring, black to the black ring.
5. Supply **12.8 V, limit 3 A**. On, wake. **A one-time look at relay K1101**, as 7.6 left it. Meter in ohms across J207, pin 1 to pin 2. Open or closed: ____. Touch TP501 to TP503 briefly: that is a reset. J207 reads the same: ____. You can see this state only now, because every self-test leaves the relay closed.
6. USB in, console open, `bq id`, `bq ram`. Both again, because 7.23 ended in a shutdown. From here on don't reset the processor and don't close the console: after a restart it may refuse everything with `ALERT is low` ⚠️, and you'd have to switch off and start at line 5. <!-- sim_ok is lost on an ESP32 reset while the BQ keeps COV 3643 mV in RAM: bringup-fw.md to-do 3 -->
   **Does the 5 V gate supply come back by itself?** Meter on pin 5 of U802 (picture in 7.28) and TP304. `reg2 off`: about 0 V: ____. `bq cfgupdate`, measure again, 0 V or 5 V: ____. Then `reg2 on`. Either answer is fine; if it is 5 V, line 10 proves nothing: write that down. <!-- src: bench-checks.md 29, bringup.md 9a -->
7. Meter on volts across the 12 Ω resistor. The orange ring is under 1 V: ____
8. Type `bq reg2wrong`.
9. Orange ring under 1 V again. Type `bq ram`, then `test`.
10. Orange ring under 1 V again. Type `reg2 off`, then `test`.
11. Type `bq id`, then **`bq ram` once more**, every line `ok`. Then `reg2 on`.
12. **Leave everything on.** Go to 7.25.

| After | Must say | Reading |
|---|---|---|
| `bq reg2wrong` | `E_OTP_REG2`, and the 12 Ω never gets a steady voltage | ____ |
| `bq ram` and `test` | `E_NONE` | ____ |
| `reg2 off` and `test` | `E_REG2`, with G3 and C3 both `fail` | ____ |

<!-- src: bringup.md 9a -->
**If it's wrong:** `test` fails with the right settings: look up the failing line in 7.30. `precharge cooling (10 s)`: just wait and repeat. The console is halted: switch off, wake, and start again at line 5.
**Hands off:** the 12 Ω resistor takes about 14 W while it is on.
**Stop if:** any of the three answers is different. The firmware has to be fixed before anything is burned in.

![Bench wiring for 7.24 to 7.34: supply, C02, simulator, bench bank, 12 Ω on C04, 91 Ω on C05](fig/bench_wiring.png)

### 7.25 Gate: before the permanent memory is written
*bring-up step 9 · 10 min · live: as in 7.24, everything stays on*

**Why:** the next step can't be undone. A bit, once written, stays. A wrong value means a new board: there are three unopened ones, but the hand-fitted parts were bought for one.

| Check | Limit | Reading |
|---|---|---|
| 7.21, chip number | PASS | ____ |
| 7.22, every settings line | `ok` | ____ |
| 7.23, all protections | tripped as written | ____ |
| 7.24, right settings | `E_NONE` | ____ |
| 7.24, both wrong settings | refused as written | ____ |
| The last `bq ram`, since the last power-off | every line `ok` | ____ |
| Boot line | `OTP writer in this build: YES` | ____ |
| The watchdog trial in 7.23 has a result | passed or failed | ____ |
| The settings list for this image, `7.3` or `7.4`, has been cleared for writing | yes. ⚠️ Not yet, on 25 December: it depends on 7.23, line 1 (temperature), line 5 (overvoltage) and, for `7.4`, line 4 (watchdog). Send ops those readings and wait for the answer | ____ |
| 7.23, line 1, all TS3 readings, with the settings list that is now loaded | within 10 of the table | ____ |
| `rd 9263`, last two digits | trial failed: 00. Passed, second image: 02 | ____ |
| `rd 92B2` | trial failed: 0x003C. Passed, second image: 0x0002 | ____ |
| Simulator on J201, no cell connected anywhere | yes | ____ |

**If the watchdog trial passed, don't write yet.** The watchdog's two settings belong in the permanent memory too. Off, only USB in: ops sends the **second OTP image** and reads it back. The console must say `WITH HOST WATCHDOG 2 s, 43 registers` (46 if the three temperature settings were added): ____. Then do 7.22 from line 5, 7.23 without lines 1, 2 and 4, and 7.24 again, and come back here. That is about 1 h 50 min more ⚠️. **If it failed,** go on with the first image. <!-- src: bringup.md 9 -->

**Why the two `rd` lines:** the write burns in whatever stands in the temporary memory, so the trial's values must be gone.

**Any box outside its limit: stop, and don't write.** Nothing is lost by waiting.

### 7.26 Bring-up step 9: write the permanent memory
*20 min · live: 11.3 V on C02 and the simulator · can't be undone*

**Why 11.3 V:** the chip's maker allows writing only in a window of supply voltage; the firmware enforces 10 to 12 V. <!-- src: bringup-fw.md rule 5; bq76952.md 7.1 -->

**Second person:** not needed for safety. But have someone read line 4 aloud to you before you press Enter, if anyone is there.

1. **Don't switch anything off.** Turn the supply slowly from 12.8 V down to **11.3 V**. Not under 11.2 V: at 11.1 V the low-voltage protection you tested in 7.23 trips. <!-- calc: 4 x 2.78 = 11.12 V -->
2. Type `otp check`. Read each line. The last one: `OTP_WR_CHECK byte 0 = 0x80: ok`.
3. Look at the supply once more: 11.3 V. **Don't touch anything until line 4 has answered.**
4. Type `otp write 9236`.
5. When it says `OTP_WRITE: OK (0x80)`, switch the supply off and unplug USB. Leave it off for at least 5 s.
6. Supply on at 11.3 V, wake, USB in, `bq id`, then `rd 9236`. It must show the value written.
7. **Write on the board, with a fine marker, which settings it got: `7.3`** (first image, no watchdog) **or `7.4`** (second image, with the watchdog). The pack image has to match it. <!-- pcb 2055 -->
8. Supply off. Only USB in: have ops send the **bench** image again and read it back. The boot line says `OTP writer in this build: no`. The OTP image isn't used any more.

**Check:** `OTP_WR_CHECK` 0x80: ____. `OTP_WRITE: OK`: ____. `rd 9236` answers `= 0x00FD` ⚠️ or a number ending in FD: ____ <!-- src: bringup.md step 9 readback 0xFD; rd reads 16 bits, so the upper byte may be the next register -->
**If it's wrong:** any gate before line 4 is refused: nothing was written. Read the reason. `B+ not 10-12 V`: set the supply. `no full RAM trial this power-up`: `bq ram`, then line 2 again.
**Stop if:** `OTP_WRITE` isn't OK. Don't write a second time. Copy everything.

### 7.27 Bring-up step 10: does the chip protect by itself?
*30 min · live: 12.8 V on C02 and the simulator*

**Why:** this is the point of the permanent memory: the protections work even if the processor is dead. So you hold it in reset.

1. Off for at least 5 s. Take the 12 Ω off C04 and tape its ends; C04 stays in J204. C05 and the bank come off. Supply **12.8 V, 500 mA**. USB out.
2. Connect TP501 to TP503 with a short wire (solder it on lightly). The ESP32 now stays in reset.
3. On. Press the button.
4. Measure REG2, DDSG and DCHG as in 7.23.
5. Turn down to 10.8 V, then to 10.0 V, as in 7.23.
6. Off. **Take the wire off.**

| Check | Limit | Reading |
|---|---|---|
| REG2 at C415 | 4.5 to 5.5 V | ____ |
| DDSG and DCHG at 12.8 V | both high | ____ ____ |
| DDSG at 10.8 V after a few seconds | low | ____ |
| +5V at 10.0 V after about 5 s | 0 V | ____ |

The open-thermistor test isn't repeated here: you would have to unsolder one. Pulling the simulator out isn't a substitute. <!-- bringup.md step 10 says "repeat 8"; reported -->
**If it's wrong:** same results as in 7.23 are required. Anything else: stop, and don't write again.

7. Still off: clip the 12 Ω back on C04, plug C05 with its load back in. Supply limit 2 A, wake, USB in, `bq id`. The simulator check must pass again: type `reg2 on` and read the answer: ____

**If the console says `ALERT is low` here:** ⚠️ a possible trap, not proven either way. With the permanent settings the console's own simulator check can trip the over-voltage limit (3.64 V a cell). Switch off, wake, `bq id`, and try once more. Still refused: copy the output and stop; the firmware needs a change, not your board. The firmware agent has it on its list to fix before the boards arrive. <!-- COV 72 x 50.6 = 3643 mV, delay ≈ 250 ms, cells rise to ≈ 4.18 V; bringup.c rise_check cov_usable; reported to firmware -->

### 7.28 Bring-up steps 11 and 11b: no output without the 5 V gate supply
*80 min ⚠️ · live: 12.8 V on C02, the simulator and both loads*

**Why:** below 4.5 V the gate transistors would switch on only halfway and burn. So nothing may switch on until that supply is really there. The board can't measure it itself; only you can.

**Where:** pin 5 of U802 for the contactor (right half, left of Q802) and pin 5 of U1002 for the relay (left half, left of Q1002). Both are small five-legged chips. The right side has only two legs; pin 5 is the farther one. <!-- board file: U802.5 (169.2, 48.2), .4 (169.2, 46.2), Q802 (180); U1002.5 (39.7, 31.2), .4 (39.7, 29.2), Q1002 (46.6) --> Find both on the picture before you switch on.

1. Loads as in 7.24, without the bank. **The quick drain (1 kΩ) from C02's red ring to its orange ring:** without it the program refuses `out gv14`. Supply 12.8 V, limit 2 A. Wake, `bq id`. Red ring to orange ring: under 1 V: ____ <!-- src: bringup.md, "the lead" -->
2. `reg2 off`. Measure both pins to TP304: 0 V.
3. Meter across the 12 Ω. Type `out gv14`. Then meter across the 91 Ω, `out rly`. Neither may get voltage. Each command ends by itself after 5 s. **0 V counts only below a line that starts `ON: ` and names that output:** ____ ____. `REFUSED: ` and a reason means nothing was switched, so 0 V proves nothing. The quick drain of line 1 is then probably missing or loose. That holds for every `out` command from here to 7.32. <!-- pcb 2043, 2187; bringup.md -->
4. Black probe on TP304, red on C04's **black** wire (X2). `out gv14` again: it stays at about 12.8 V. That too counts only below an `ON: ` line: ____
5. `reg2 on`. Measure both pins: 4.5 to 5.5 V. Repeat line 3.
6. Wait until both loads are at 0 V, then type `off`. The board goes dark. The console refuses `off` while an output is on.
7. **Falling supply.** On, wake, `bq id`, `reg2 on`. `out gv14`, and within its 5 s turn the supply slowly down to 0 V. The 12 Ω goes off once and doesn't come back: ____. The same with `out rly` and the 91 Ω: ____ <!-- bench 25 -->
8. **Sending an image while an output is on.** 12.8 V again, wake, `bq id`. `out gv14`, and ops starts sending the bench image within the 5 s. The 12 Ω goes off: ____ <!-- bench 26 -->
9. **Shorted button.** Hold the button, type `shut`, keep holding, type `shut` again. Write down DDSG, the 5 V, pin 5 of U802 and the supply current after each: ____ ____. This is a record for the firmware agent; there is no limit. <!-- bench 28 (a) -->
   **Then the same as if one transistor had failed, 30 min ⚠️.** The question: with Q801 shorted, does the coil really go off, and does it stay off? <!-- bench 28 (b); bringup-fw.md, shut time and shut reg2off -->
   - Off. The 12 Ω stays on C04, **never the real coil**. Limit 2 A. USB in the whole time.
   - Solder a thin wire from D801, pin 1, to the C04 contact of the 12 Ω that isn't pack plus (J204, pin 2). D801 is the small three-legged part just left of Q801; pin 1 is the upper one of its two left legs. **Don't touch the single leg on its right:** that is Q801's gate. The lower left leg isn't connected, so a touch there does no harm. Ops shows you the pad. <!-- bms.kicad_pcb: D801.1 GV14_MID at (176.1, 42.5) in the plan's coordinates, Q801 (181.3, 40.8), J204.2 GV14_X2 -->
   - Wake. The 12 Ω is on by itself, about 14 W: hands off. `bq id`, `reg2 off`: it goes off and stays off: ____. **It stays on: stop.** REG2 is fed from somewhere else. Tell the pcb agent.
   - Mark on the board: `7.3` or `7.4`: ____. On `7.4`, an "off" about 2 s after the command `shut time` or `shut reg2off` may be the chip's own watchdog. It doesn't count as the command's doing. The console warns you itself: `THE BQ'S HOST WATCHDOG IS ON (2 s)`. <!-- pcb 2187 -->
   - Meter on C415, left end (REG2). Button free: `bq id`, `reg2 on`, `shut time`. Copy everything it prints, and write down whether REG2 comes back: ____
   - Wake, `bq id`, `reg2 on`, `shut reg2off`. Copy everything: ____
   - Both once more, with the button held down through each command: ____ ____
   - Off. **Unsolder the wire.** Meter from J204 pin 2 to D801 pin 1: no beep: ____. Left on, the contactor's safety switch is bridged.
   - The 12 Ω came back after a command: write it down and send the times to the firmware agent before the board goes into the pack. If REG2 came back, the same is measured once more with the scope, in the session of 7.32.
10. Off. **The quick drain off.** Instead, a short wire from the red to the orange ring. Limit **0.5 A**, all outputs off. At 11.3 V and at 13.0 V: `adc`, then `reg2 on`, and the meter on TP901 and TP301. Write down everything `adc` prints, the four cell voltages that `reg2 on` prints, and both meter readings: ____ ____ <!-- bench 30; pcb 2049: firmware compares LOAD+ with the sum of the cells -->
    - **Cells against stack:** `cells added` minus `stack`, at both voltages: ____ ____ mV. Over 500 mV either way is a fault: stop and find it. In the pack, more than 600 mV refuses every close. <!-- bringup-fw.md item 13; firmware 2153 -->
    - **The board's error on the output voltage:** `PACK pin raw` minus the meter on TP901, at both voltages, then the mean, in whole mV: ____. Outside −500 to 500: a fault, find it. Otherwise store it, outputs off: `cal load_off=NUMBER`, with its minus sign if it has one. <!-- bringup-fw.md, calibration checklist, load_off -->
    - Type `adc` again at both voltages: LOAD+ now matches the meter on TP901 within 50 mV: ____ ____. A wrong sign doubles the error. Without this number a healthy pack can refuse to close.
11. Off. **Take the wire off at once.** Left on, it bridges the contactor. On again: the orange ring falls: ____

| State | Pin 5 of U802, U1002 | 12 Ω | 91 Ω | Reading |
|---|---|---|---|---|
| REG2 off | 0 V, 0 V | 0 V | 0 V | ____ ____ ____ ____ |
| REG2 off, X2 during `out gv14` | | X2 stays about 12.8 V | | ____ |
| REG2 on | 4.5 to 5.5 V, both | about 12.8 V for 5 s | about 12.8 V for 5 s | ____ ____ ____ ____ |
| After `off` | | 0 V | 0 V | ____ ____ |

<!-- src: bringup.md 11, 11b; I1, I2, I4 -->
**If it's wrong:** REG2 is there and a load stays dead: C04 or C05 isn't clicked in, or a clip has slipped.
**Stop if:** either load gets voltage while REG2 is 0 V. **Reject the board:** a hidden bridge feeds the gates.

![Pin 5 of U802 and of U1002](fig/reg2_pins.png)

### 7.29 Bring-up step 12: the thermistors
*15 min · live: 12.8 V on C02 and the simulator*

**Why:** they decide whether the pack may charge. A cold solder joint shows here as a wrong temperature.

1. Let the board and the simulator lie side by side for 15 min. Write down the room temperature: ____ °C.
2. Type `ntc` and the room temperature in tenths, so `ntc 215` for 21.5 °C.
3. Compare the millivolts of TH1301, NTC4 and NTC5 with the table in 7.2, **not with the PASS or FAIL behind them**: those assume 25 °C. **Only the last three lines count for the protection chip's channels:** they are judged against your room.

| Check | Limit | Reading |
|---|---|---|
| TH1301, NTC4, NTC5 | table value for your room, ± 0.03 V | ____ ____ ____ |
| Last three lines: error of BQ TS1, TS3, DFETOFF, in tenths of a degree | `PASS`: within 10. If 7.23, line 1, found an error that wasn't corrected, it fails with that same number | ____ ____ ____ |

<!-- src: bringup.md step 12 -->
**If it's wrong:** about 3.3 V is an open thermistor, 0 V a short. TH1301 is on the board itself and warms up with it: measure soon after switching on.

### 7.30 Bring-up step 13: loads on, and the full self-test
*20 min · live: 12.8 V on C02, the simulator, both load resistors and the bench bank*

**Why:** the same test runs in the pack at every start. Here it runs for the first time with the permanent settings.

1. Loads, simulator and **bench bank** as in 7.24, connected with everything off. Supply 12.8 V, limit **3 A**. On, wake.
2. Orange ring under 1 V: ____. `bq id`, then `test`.

**Check:** the answer contains `"fault":"E_NONE"` and `"latched":false`. B0, B1a, B1, B2, G0 to G4, C0 to C4, B1b, P1, P2, P3, P4 and V1 say `pass`. M1 and M2 say `not_tested`, which is right here. <!-- src: selftest.c, ST_CHECKS -->
**If it's wrong:** a G line fails: C04, the 12 Ω or its clips. A C line: C05 or the 91 Ω. B2: a thermistor. V1: relay K1101 or Q1101 and Q1102. P1 to P4 say `not_tested`: the orange ring still held over 1 V; drain it and repeat. P3 fails: is the bank's chain really 5 kΩ, is its red lead on the orange ring, is F202 in? Copy the whole answer in every case.

### 7.31 Bring-up step 14: precharge
*30 min · live: 12.8 V on C02, up to 12.8 V on the orange LOAD+ ring*

**Why:** before the contactor closes, the inverter's empty capacitors are filled slowly through resistor R911. The real bus is stood in for by one large capacitor.

**Have ready:** the bench bank (from 7.23a), glasses, a thermocouple if you have one.

1. Off. Measure R911, the big wired resistor: 10 Ω: ____. Its value sets the peak current, so no scope is needed. <!-- src: bringup.md scope note, step 14 -->
2. Bench bank on: red to the orange ring, black to the black ring. Say it aloud. Glasses on.
3. Supply 12.8 V, limit **3 A**. On, wake, `bq id`. The quick drain from red to orange is off: ____
4. Drain the bank until the orange ring is under **0.1 V**: 20 s with the quick drain across it, then take the drain off. Type `pre static`.
5. Orange ring still under 1 V: ____. Type `pre`.

| Check | Limit | Reading |
|---|---|---|
| `LOAD+ below B+ at 500 ms` | 0 to 1000 mV, PASS | ____ |
| `LOAD+ pump static mV` | 0 to 100, PASS | ____ |
| Peak current, calculated: 12.8 V divided by R911 | 1.2 to 1.6 A | ____ |
| R911 right after, thermocouple on it | under 60 °C | ____ |

<!-- src: bringup.md step 14 -->
**If it's wrong:** `STOP: step 14 failed`: is the capacitor the right way round, is F202 in, is the chain 5 kΩ? Then switch off and on; the console is halted until then.
**Stop if:** R911 smokes or stays hot. It takes 21 W if it is ever driven steadily.
6. Off. **Drain the bank until the orange ring reads under 1 V**, then take it off.

### 7.31a Gate: how fast do the outputs drop after a crash?
*bring-up step 15, first part · 90 min ⚠️ (a guess) · live: 12.8 V on C02, the simulator and one load resistor at a time · needs a scope*

⚠️ **Don't do this step as written.** No oscilloscope will be used. A shorter version is being written: the output must go off by itself, without any timing. <!-- Chris 29 Dec, MB-56 -->

**Why:** when the program crashes or hangs, the contactor has to open by itself. The firmware does that by dropping its outputs before it restarts. ⚠️ That has only been tested on a computer. Here you measure it, with resistors instead of the coils, before the real contactor is connected in 7.32. <!-- src: runtime-safety.md section 11; firmware agent, 24 Dec -->

**Have ready**
- The **reset test** image, from ops
- The two load resistors on C04 and C05, still there from 7.24
- The quick drain (from 7.23a): it is a 1 kΩ with a clip lead at each end

**Tools:** scope with two channels, ×10 probe (not ordered yet; borrow one; keep it until 7.39a is done).

1. Supply off, only USB in: ops sends the **reset test** image and reads it back. The first console lines say that K1101 is fitted: ____
2. 12 Ω on J204, 91 Ω on J206. **Shunt unplugged, bench bank off, no contactor, no cell.**
3. The quick drain from C02's red ring to its orange ring. Without it, the program refuses to switch the contactor output on.
4. Scope ground clip on C02's black ring. Channel 1 on J202, pin 6: it falls at the moment of the crash. Trigger on that. Channel 2 on the left end of R801 (contactor), later the **right** end of R1001 (relay; its left end is ground) and the left end of R903 (precharge). Ops shows you the pads. <!-- src: bms.kicad_pcb: R801 pad 1 = GV14_EN, R1001 pad 1 = CHG_RLY_EN, R903 pad 1 = PRE_EN1 -->
5. Supply 12.8 V, limit 2 A. On, wake, USB in, console open.
6. **Before every line of the table:** `bq id`. If it then refuses, stop and ask the firmware agent. <!-- bq id alone is enough with the permanent memory written: firmware 2039, from the code, not run on hardware --> Type the command. The output comes on, and 0.1 s later the program crashes. The console must have said `ON: ` first. Read the time from channel 1 falling to channel 2 falling.
7. Then the whole table with `rly` instead of `gv14`, and with `pre`. The precharge switches itself off after 0.5 s: with `loop`, `core` and `ota` only look that it is low by 0.55 s and stays low.

| Type | Low after the trigger, at most | Reset reason | `gv14` | `rly` | `pre` |
|---|---|---|---|---|---|
| `crash abort gv14` | 1 ms | 4 | ____ | ____ | ____ |
| `crash restart gv14` | 1 ms | 3 | ____ | ____ | ____ |
| `crash ota gv14` | 0.5 s and 1 ms ⚠️ | 3 | ____ | ____ | ____ |
| `crash loop gv14` | 1.1 s | 6 | ____ | ____ | ____ |
| `crash cs0 gv14` | 0.33 s ⚠️ | 5 | ____ | ____ | ____ |
| `crash cs1 gv14` | 0.33 s ⚠️ | 5 | ____ | ____ | ____ |
| `crash core gv14` | 1.0 s ⚠️ | 5 | ____ | ____ | ____ |

<!-- src: runtime-safety.md section 11; the 10 % on the two watchdog times from the firmware agent, 24 Dec. The 1 ms accepted by pcb, 24 Dec (bench check 9) -->
**Also:** once low, the signal stays low through the whole restart, without a pulse.

8. Off, USB out. **The quick drain off the red and orange rings.** Left on, the later self-tests refuse to close. Then only USB in: ops sends the **bench** image again and reads it back: ____

**Any box outside its limit: stop.** The board gets no contactor and no charger. Go on with 7.32 only once the firmware agent has seen the numbers.
**Check:** seven lines, three outputs, the quick drain off, and the bench image back on the board.
**If it's wrong:** copy the scope picture and the console text for the firmware agent. Nothing on your side cures it.
**Stop if:** a signal stays high for more than 1.5 s. Switch the supply off.

### 7.32 Bring-up step 15: the real contactor and its kick
*95 min ⚠️ · live: 12.8 V on C02, the simulator and the contactor's coil · needs a scope*

⚠️ **Don't do this step as written.** No oscilloscope will be used. A shorter version is being written: the output must go off by itself, without any timing. <!-- Chris 29 Dec, MB-56 -->

**Why:** when a coil is switched off it kicks. The transistor stands 100 V, and the clamp inside the contactor is only a listed value. Measure it once, before the board drives the contactor in the pack. <!-- src: bringup.md scope note; limit B+ + 80 V. ⚠️ 100 V rating of Q801/Q802 -->

**Only the coil, only here.** Nothing is on the contactor's big contacts. A crash of the program is no danger here: the time was measured in 7.31a, and off at the supply opens it as well.

**Where the contactor is:** in the finished power bay on the bench (from section 9, up to 9.23). C04 is still **loose**: its splice to the contactor's leads, 6.25, is made only after this section, in 9.24. If this step fails, the contactor can still come out without cutting a splice.

**Have ready**
- The power bay with the contactor, on the bench. **Its big contacts carry nothing**: no fuses in, nothing on the bars or the SB175
- Cable C04 with its bare ends, two insulated test clips
- The quick drain (from 7.23a) and a short wire with a clip at each end

**Tools:** scope of about 1 MHz or more with a ×10 probe rated for at least 100 V, two channels if possible (not ordered yet; borrow one), multimeter.

⚠️ **Three more measurements belong in the same scope session.** The last rows of the table. Ops shows you the points; the first one needs the reset test image. <!-- bench-checks.md 9, 29, 31; src: bringup.md step 15, bench check 9; bringup-fw.md to-do 4 -->

1. The quick drain from C02's red ring to its orange ring, for this whole step. First with the 12 Ω still on C04, limit 2 A: `out gv14`. The 12 Ω gets 12.8 V for 5 s, then 0 V: ____. That it stays off with either signal missing is what G1 and G2 in the self-test have shown.
2. Off. Take the 12 Ω off. Uncoil the contactor's two leads in the bay. Clip C04 **red to the contactor's red lead (+), black to its black lead (−)**. Right way round matters: the coil has a polarity. ⚠️ What the wrong way does isn't in our notes. Tape the clips apart from each other and from the bay's copper.
3. Probe tip on C04's **black** wire (X2). Probe ground clip on C02's **black** ring and nowhere else: a scope's ground is joined to mains earth, like the server's. Probe and scope both set to ×10.
4. Scope: 20 V a division, 1 ms a division, trigger on a rising edge at 25 V, single shot.
5. Supply **12.8 V, limit 5 A**: the coil pulls 3.9 A for up to 75 ms, 5.2 A at worst. If it chatters instead of one clack, switch off and tell the pcb agent: don't keep trying. <!-- src: GV14 sheet; bringup.md supply limit -->
6. On, wake, `bq id`, `out gv14`. It clacks. After 5 s it opens, and the scope triggers.
7. Write down the peak. Do it three times.
8. Now time the opening. Off. Red ring to orange ring: put the short wire there in place of the quick drain, because line 8 needs that resistor. Then the quick drain's 1 kΩ from supply + to stud A1; stud A2 to supply −. That is 13 mA, so the contacts still count as unloaded. Second probe on A1. Trigger as before. `out gv14` again.
9. Read the time from X2 rising to A1 rising.
10. Off. **The short wire off, at once.** Left on, it bridges the contactor. Take everything off the two studs. Coil the contactor's leads and tape their bare ends again, each one alone.

**The charger relay, same session.** Take the real one, [RLY]. It is still loose now: it goes in at 11.12. The firmware counts on it opening in time, and so far that is an estimate. <!-- bench-checks.md 35 (a) -->

11. Take the 91 Ω off C05. Push C05's **red** wire onto the relay's tab **86** and **blue** onto **85**. Tape C05's white wire off, alone. <!-- sheet C05 -->
12. The quick drain's 1 kΩ from supply + to the relay's tab 30. Tab 87 to C02's black ring. Nothing else on those two tabs. Supply 12.8 V, limit 2 A.
13. Channel 1 on the **right** end of R1001 (its left end is ground), trigger on falling. Channel 2 on tab 30. On, wake, `bq id`, `reg2 on`, `out rly`. The console says `ON: ` and it clicks. Type `stop`. Read the time from channel 1 falling until tab 30 is up **for good**. Ten times; write down the longest.
14. Off. The relay off, the 91 Ω back on C05. **Over 20 ms: tell the firmware agent before the board goes into the pack.**

| Check | Limit | Reading |
|---|---|---|
| Highest voltage on X2, three times | at most B+ + 80 V, so 92.8 V; expect about 55 V above B+ | ____ ____ ____ |
| Coil release to contacts open | maker says 12 ms at most; the pack limit is 25 ms ⚠️ | ____ |
| Forced reset: precharge pump store under 0.5 V, no pulse at either coil of K1101 | needs the reset test image; its first console line must say K1101 fitted | ____ |
| 5 V gate supply after `reg2 off`: time to fall under 0.5 V | 30 ms at most | ____ |
| From the end of the command to DDSG, and to DCHG, both ways | 1 ms at most | ____ ____ |
| Charger relay opens, ten times (lines 11 to 14) | 20 ms at most, bounces included; the maker says 2 ms ⚠️ without a clamp | longest ____ ms |

**If it's wrong:** it doesn't clack: the supply ran into its limit, or red and black are swapped. The scope shows nothing: trigger level or the ×10 setting.
**Stop if:** the peak is above 92.8 V. This contactor doesn't go on this board. Don't make the splice in 9.24.

![Power bay on the bench: C04 clipped to the coil leads, probe on X2, ground clip on the black ring](fig/scope_x2.png)

### 7.33 Bring-up step 16: charger relay output and mains sense
*25 min · live: 12.8 V on C02 and the 91 Ω; later only 5 V from USB*

**Why:** AC_SENSE tells the board that the charger is plugged in. Two voltages catch a wrong resistor that one would miss.

1. 91 Ω on C05 as in 7.24, supply on C02 at 12.8 V, 500 mA, wake, `bq id`, `out rly`: 12.8 V across it for 5 s, then 0 V: ____
2. Supply **off**. Take C02 off the supply completely. **The next test voltage must never reach C02's red ring.**
3. Supply **+** to C05's **white** wire, supply **−** to C02's black ring. Limit 50 mA.
4. USB in. Set each voltage from the table with the meter, then type `ac`.

| Supply | The line that counts | Reading |
|---|---|---|
| 14.6 V | 969 to 1071 mV | ____ |
| 7.3 V | 485 to 536 mV | ____ |
| 0 V | 0 to 50 mV | ____ |

<!-- src: bringup.md step 16, st_bringup windows; J206 pin 5 AC_SENSE -->
**Normal:** each `ac` compares one reading with all three windows, so two of the three lines always say FAIL. Only the line for the voltage you set counts.
**If it's wrong:** always 0 mV: the white wire is on the wrong pin; it must be in J206 pin 5.

### 7.34 Bring-up step 17: the inverter's remote relay
*20 min · live: 12.8 V on C02 and the simulator*

**Why:** this relay holds the inverter off during precharge. A single missed switch would leave the inverter on.

1. Supply back on C02 as before, 12.8 V, 500 mA. On, wake, `bq id`.
2. Type `inv 1000`. That is 500 times on and off; it clicks for about a minute. Then **a second time**, for the 1000 cycles the design asks for. <!-- src: bringup.md step 17 -->
3. Meter in ohms on J207, pin 1 to pin 2: closed. This is "inverter off". Press lightly on the relay with a wooden stick: it stays closed, and the console still reports the inverter as off. This proves the relay's pins 5 and 8, which 7.6 couldn't. <!-- src: bringup.md 0a -->
4. Touch TP501 to TP503 for a second. Measure again. Switch off for 10 s, wake, measure again.

| Check | Limit | Reading |
|---|---|---|
| `inverter remote: 1000 pulses`, both runs | 0 mismatches, PASS | ____ ____ |
| J207 after `inv` | under 1 Ω | ____ |
| J207 and the console's inverter state, relay pressed lightly | unchanged | ____ |
| After reset, and after power-off | unchanged | ____ ____ |

<!-- src: bringup.md step 17; h_inv: off = SET = shorted -->
**If it's wrong:** mismatches: K1101's legs 8 and 9 or Q1101 and Q1102. About half or all of them: look first whether the relay sits the right way round, against your photo from 7.6. The state flips by itself: stop; a stray pulse reaches the coil.

### 7.35 Bring-up step 18: LED supply
*25 min · live: 12.8 V on C02, 5 V on C08 · needs C08*

**Have ready**
- [R47] ×1 Load 4.7 Ω, 10 W (DigiKey)

**Why:** a short on the LED board must not pull the processor down with it.

1. Off. C08's plug in J205. Its other end is free: **the LED board is not connected.** Clip the 4.7 Ω between pin 1 (red) and pin 3 (black) of the free plug.
2. Supply 12.8 V, limit 2 A. On, wake, `bq id`.
3. Meter across the 4.7 Ω. Type `led on`. It switches off after 10 s.
4. Type `led off`. Take the resistor off. Short pin 1 to pin 3 with a wire.
5. Type `led on`, then at once `in`. Watch TP303 with the meter.
6. `led off`. Take the wire away.

| Check | Limit | Reading |
|---|---|---|
| 5 V rail with about 1 A | 4.8 to 5.1 V | ____ |
| `LED_FLT_N` in `in` during the short | 0 | ____ |
| TP303 during the short | doesn't dip | ____ |

<!-- src: bringup.md step 18 -->
**Hands off:** the resistor gets hot, about 5 W.
**If it's wrong:** the rail is missing: look at D1201 and J205. TP303 dips during the short: stop.

### 7.35a What an earth fault at the LED board looks like
*LED bring-up steps 10 and 11 · 30 min · live: 14.6 V on C02 and the simulator, LED board dark · needs C08*

**Why:** the LED board is the pack's part closest to the front metal. If its ground touches the case, the insulation monitor must see it. **The alarm itself doesn't work yet** ⚠️: the firmware can't store what a healthy pack reads, so it can't raise it. Today you only prove that the reading moves far enough. <!-- src: led/design/bringup.md 10, 11; bringup.md step 25 -->

**Have ready**
- [R100K] ×1 Resistor 100 kΩ (DigiKey)
- [R10K] ×1 Resistor 10 kΩ (DigiKey)
- [R100] ×1 Resistor 100 Ω (DigiKey)
- The tenth 1 kΩ, the LED board (from 7.5), cable C08

1. Off, loads and bank off. C08 from J205 to the LED board's J1. The board lies on cloth and touches no metal.
2. Supply **14.6 V, limit 500 mA**. On, wake, USB in, `bq id`. `ALERT is low` is normal at this voltage: each "cell" sits just above its limit. `imd` still works. <!-- 14.6/4 = 3.65 V against COV 3.64 V; BU_C_IMD has no gate -->
3. Clip one lead on the LED board's F1, the end next to J1: its ground. The other lead goes to the chassis ring H201 on the BMS board. Put each resistor of the table between them in turn, and type `imd`.

| Between LED ground and chassis ring | Expected ⚠️ calculated | Reading |
|---|---|---|
| nothing | about 456 mV | ____ |
| 100 kΩ | about 31 mV | ____ |
| 10 kΩ | about 3 mV | ____ |
| 1 kΩ | about 0 mV | ____ |
| 100 Ω | about 0 mV | ____ |
| a wire | 0 mV | ____ |

<!-- calc: R+ 4.4 M, R- 2.0 M parallel to the fault, ADC = V_chassis x 0.1; healthy 456 mV at 14.6 V: ad-dividers.md section 2 -->
4. Off. Take the resistors and C08 off.

**Check:** the 100 kΩ line already falls by more than 300 mV. The alarm will later need only about 29 mV. <!-- band 0.02 x 14.6 V x 0.1 = 29.2 mV -->
**If it's wrong:** the first line is far from 456 mV: something already touches the chassis ring, or R1311 isn't 1.8 MΩ. Nothing changes: the clip isn't on ground, or H201's ring has no contact.

**Waits for the alarm:** the same resistors again, then from B+ to the chassis ring. The alarm must come before the second fault, and the contactor must open. It's on the list in part H.

### 7.36 Bring-up step 19: the shunt and its sign
*60 min ⚠️ · live: 12.8 V on C02; about 1 A through the shunt*

**Why:** the board must know which direction is discharge. No drawing of the shunt says it, so you find out.

**Have ready**
- The Tesla shunt and its cable C01 (you have both)

1. Off. Decide which end of the shunt will face the cells. It is the end marked **A** in 8.8, the one that goes to the pack's −. If the power bay is already built, look there. Stick tape on it: **CELLS**.
2. C01 into J202. Right way round: latch up, until it clicks. Its other end is on the shunt.
3. Supply 12.8 V, limit 2 A (the 12 Ω comes in line 4). On, wake, `bq id`. Type `shunt` three times, no current through the shunt. Average the **raw** numbers and store them as in 7.38, second row.
4. Off. Current path, in this order: supply + to the 12 Ω (unclipped from C04), the 12 Ω to the shunt's **other** end, the CELLS end to supply −. The board stays on the same supply. That is the direction of discharge. <!-- discharge current returns from the load into pack minus: load end to cell end -->
5. On, wake, `bq id`, `shunt`.
6. **At the pack's speed, 10 min:** the shunt is read every 10 ms, 60,000 times. Type `shunt rate`. ⚠️ The command has only run on a computer. Let it run to the end; stopped early, it gives no verdict. Until now only 20 readings a second for 20 s have been tried. <!-- bench-checks.md 27, 32 (a) -->
7. **Does the shunt come back after a restart?** USB out, shunt plugged in, meter on TP302 (+5V) and TP304. Hold the button until the board goes dark ⚠️ and time how long +5V takes to fall under 0.5 V. Switch on again, USB in, `bq id`, `shunt`: good frames again. Then once more with USB left in. <!-- bench-checks.md 32 (b) -->

| Check | Limit | Reading |
|---|---|---|
| Frames | 20 of 20 say `frame`, none `no frame` | ____ |
| Raw reading with no current, average | within ± 300 mA | ____ |
| Raw reading with current, minus the line above | about 1070 mA in size | ____ |
| Its sign | plus or minus | ____ |
| `OC` with no current | 0 or 1, write it down | ____ |
| `shunt rate`, last line | `shunt rate: PASS`: the full 10 min, at least 99 % of the planned reads, no bad CRC, no missing reply | ____ |
| Longest time the counter stood still, and longest gap between reads | no limit, write both down | ____ ms ____ ms |
| +5V under 0.5 V after switching off, USB out / USB in | within 10 s | ____ s ____ s |
| Shunt after each restart | good frames | ____ ____ |

<!-- calc 12.8/12 = 1.07 A; steps of about 50 mA -->
**Plus:** the shunt sign in 7.38a is 1. **Minus:** it is −1. **Keep the tape on the shunt.** Fitted the other way round later, the pack counts backward.
**If it's wrong:** `no frame`: C01 is unplugged, or its yellow, green, blue and white wires are mixed up.

![Shunt on the bench: 12 Ω in series, current entering at the load end, CELLS tape](fig/shunt_sign.png)

### 7.37 Bring-up steps 20 and 21: insulation monitor, then sleep current
*45 min · live: 12.8 V on C02 and the simulator*

**Step 20: insulation monitor.** It watches for a leak from the pack to the case. Here you only check that it reacts.

**Have ready**
- [R2M2] ×1 Resistor 2.2 MΩ (DigiKey)

1. All loads off, supply 12.8 V, 500 mA. On, wake, USB in, `bq id`. Nothing touches the chassis ring H201; the server's earth is on the board's ground, and that does no harm as long as the ring hangs free. Write down B+ at TP301 with each reading.
2. Type `imd`. That is a healthy pack **and** a pack with its earth lead off: on this bench both look the same, because no lead is connected. Expect about 400 mV: ____ mV at ____ V.
3. 2.2 MΩ from the chassis ring H201 to simulator ring T2. `imd`: ____ mV at ____ V. Calculated: about 370 mV.
4. The same to ring T3. `imd`: ____ mV at ____ V. Calculated: about 490 mV.
5. Take the resistor off.

<!-- calc at 12.8 V with nominal parts; nominal ratio 0.3125 -->
**Check:** the three readings differ clearly, second below first, third above it.
**The insulation alarm won't work at first.** ⚠️ The firmware can't store its calibration yet, and it has to be measured in the finished pack anyway. Until then nothing warns you of a leak to the case. The rest of the build doesn't wait for it. <!-- st_cal.c imd_r0 range 0..0; bringup.md step 25, "doesn't hold up 23" -->

**Step 21: sleep current.** It decides how long the pack can stand on a shelf.

6. Everything off, USB out. Leave only J203, J201, J204 and J208 plugged, with C04's ends taped and no load on them.
7. Put the meter, on its microamp range, **between supply + and C02's red ring only**. The simulator's red wire stays directly on supply +, because its resistors alone take 3.2 mA.
8. Bridge the meter with a clip lead. On, wake, USB in, console, `off`. The board goes dark. USB out.
9. Now take the bridge off and read.

**Check:** about 10 µA at most ⚠️, at about 25 °C: ____ <!-- bringup.md step 21; 11 µA datasheet-maximum sum -->
**If it's wrong:** milliamps: the board is awake, or USB is still in. 20 µA or more, steadily: a leak; clean flux residue off with isopropyl, dry it, measure again.
**Before you press the button again, put the bridge back on**, or the meter's fuse blows.

---

# Part F: values to store

### 7.38 Calibration values
*20 min in all, spread over the steps · live: as in the step it belongs to*

**Why:** the pack image reads these from the board's memory. They survive a new image, because sending an image doesn't touch that storage area ⚠️ (read in the memory layout, not tried). Type `cal show` after each new image.

Outputs off. Type `cal NAME=NUMBER`, for example `cal rail_3v3=3312`. `cal show` lists everything. `cal NAME=clear` goes back to the default.

| Name | When | What to type | Allowed | Stored |
|---|---|---|---|---|
| `rail_3v3` | after 7.20 | TP303 in mV. Below 3300: store nothing | 3300 to 3350 | ____ |
| `shunt_off` | in 7.36 | average raw mA of three `shunt` runs, no current | −300 to 300 | ____ |
| `shunt_gain` | after `shunt_off`, on the bench; the firmware agent wants it before the first close in the pack | supply in constant current at 5 A, a load, the Tesla shunt and a **reference shunt of 0.5 % or better**, rated 5 A or more (not ordered yet), all in one loop. Write down the true current and the average raw mA: ____ ____. Swap the two leads **on the Tesla shunt only** and measure again: ____ ____. The number is 1,000,000 × (true 1 + true 2) divided by (raw 1 − raw 2), without its sign; the two raw readings have opposite signs. Leaves about 1 % error at worst ⚠️ <!-- src: bringup-fw.md shunt_gain; firmware 2704, 29 Dec: 5 A supply --> | 970000 to 1030000 | ____ |
| `load_off` | in 7.28, line 10 | `PACK pin raw` minus the meter on TP901, in mV | −500 to 500 | ____ |
| `ntc_off` | in the closed pack, after at least 1 h at rest | air minus TH1301, in tenths of a degree. For the display only | −150 to 150 | later |
| `imd_r0` | in the finished pack | only 0 is accepted for now | 0 | not possible yet |

<!-- src: st_cal.c CAL_FIELDS; bringup-fw.md calibration checklist -->
**Check:** the board answers `cal: rail_3v3 saved`, and `cal show` lists it without `default` after a power-off.
**If it's wrong:** a number is refused: it is outside the allowed range. Look for the cause; never trim the number to fit.
**Without `shunt_gain`** the current reading can be off by up to 3 % ⚠️, the width of the window. A clamp meter isn't good enough to replace the reference shunt: it is itself 2 to 3 % off. <!-- src: bringup-fw.md calibration checklist -->

---

# Part G: the pack image

### 7.38a Bring-up step 21a: load the pack image
*60 min ⚠️ · live: first 12.8 V on C02 and the orange ring, then only 5 V from USB, then 12.8 V again*

**Why:** only this image can close the contactor in the pack, and only it has Wi-Fi. Its settings must match the board in front of you. A setting you can't see is a setting you can't trust.

**You can't do this step yet.** ⚠️ No released pack image exists on 24 December. It comes from the firmware agent, after 7.15 to 7.37 have passed on this board. Until then the bench image stays on, and the board doesn't go into the pack.

**First, one measurement that needs the bench image still on the board:** how fast does the precharge node lose its charge by itself, with F202 out?

1. Off. Pull F202. Loads and bank off. Supply 12.8 V, 500 mA. On, wake, USB in, `bq id`.
2. The 10 kΩ resistor (from 7.35a) from supply + to TP901 for 5 s. Take it away and type `adc` at once, then five times more, a second apart. Read LOAD+: ____ ____ ____ ____ ____ ____ mV <!-- src: bench check 16a (a) -->

**Good:** the first reading is already under 1.0 V, or all stay above 10.8 V. In between: tell ops, because the firmware could mistake a blown fuse for a healthy output. R_BLEED in 7.39 is there to settle that.

**Then the image:**

3. Ops asks you to type two passwords into a window on the server's desktop, titled "BMS Wi-Fi": the **Wi-Fi password** (8 to 63 characters) and the **website password** (16 to 64 characters). Nobody else sees them. Keep them in your password manager, not in this plan. ⚠️ This window will change before the boards arrive.
4. Go through the table with ops **before** anything is sent.

| Setting | Must be | Answer |
|---|---|---|
| Released by the firmware agent, version | yes | ____ |
| Made for the settings mark on this board, `7.3` or `7.4` (from 7.26). There is one pack image for each; the wrong one reports a settings fault at start | the same | ____ |
| Contactor control | on | ____ |
| Relay K1101 | on | ____ |
| R_BLEED (`LOADP_BLEED`) | **off** for now; it goes on in 7.39 | ____ |
| Shunt sign, from 7.36 | 1 or −1 | ____ |
| Both passwords | "set", not "placeholder" | ____ |
| Signed, so that later updates over Wi-Fi are accepted | yes | ____ |

5. Supply off. Only USB in. Ops sends the pack image, reads it back and compares: ____
6. Supply on, wake, console open. One line at boot must read: `settings: contactor core ON, K1101 fitted, LOAD+ bleed not fitted, shunt sign +1, Wi-Fi password set, website password set`. The sign is the one from 7.36, so −1 is possible. Compare word by word: ____ <!-- main.c:350; bringup.md 21a -->
7. **Does the Wi-Fi start leave the protection chip alone for too long?** <!-- bringup.md 21a (6b426d04); pcb 2216, 2220; firmware 9fe8db76 -->
   - Supply off first. The 12 Ω, on its metal plate, on C04 in J204; the 91 Ω on C05 in J206. F202 back in: ____. The bench bank stays off. The simulator stays in. No contactor, no charger, no cell. **Why the loads:** without the 12 Ω the board reports `E_GV14`, and that hides the fault you're looking for.
   - Supply **12.8 V, limit 3 A**. Meter on volts across the 12 Ω. **It has voltage for more than 1.5 s: supply off at once.** Hands off, it gets hot.
   - Start the board **10 times**: supply off, 5 s, on, wake, console open. About 1 s after each start it prints `BQ: longest time without a frame over the Wi-Fi start … ms`. ____ ____ ____ ____ ____ ____ ____ ____ ____ ____ ms
   - **A start doesn't count,** and you do one more, if you missed the line, or if it prints `E_GV14` or `E_X2`: then check the 12 Ω's leads first. Other faults don't matter here.
   - Longest **under 1,500 ms**, and no `E_BQ` in ten starts that count: good.
   - Otherwise tell the firmware agent. **A board marked `7.4` then doesn't go into the pack yet:** its chip switches off after 2 s of silence.
   - A line that begins `BQ host watchdog had opened the outputs`: write it down and tell the firmware agent. What it goes on to say matters: <!-- pcb 2223; main.c:342 -->
     - `gone after … ms`: no failure.
     - `NOT GONE after … ms`: **a failure, like `E_BQ`.** The board doesn't go into the pack until the firmware agent has looked at it.

**Any setting that differs, or that the boot text doesn't show: stop.** No 7.39 with it. <!-- src: bringup.md 21a -->
**Check:** the read-back is the same, and the boot text shows the same settings as the table.
**If it's wrong:** the website password is still the placeholder: the page then refuses to close, open and clear, and refuses updates.

### 7.39 Bring-up step 21b: the pulled fuse, and R_BLEED
*120 min · live: 12.8 V on C02 and the simulator, up to 12.8 V on the orange ring*

**Why:** with F202 blown or a clip loose, the precharge does nothing, and the contactor would close onto empty capacitors: a current surge that can weld it. The firmware must notice and refuse. R_BLEED empties the dead piece of copper behind F202 so quickly that the two cases can't look alike. This has to pass before the contactor ever closes in the pack. <!-- src: bringup.md 21b, bench check 16 -->

**Have ready**
- [RBLEED] ×1 Resistor 100 kΩ, size 2512, RC2512FK-07100KL (DigiKey)
- [C470] ×1 Capacitor 470 µF, 25 V (DigiKey)
- The bench bank and the quick drain (from 7.23a), shunt, 12 Ω, 91 Ω

**Tools:** iron, 5-minute epoxy, multimeter, a thermometer, hot air on its lowest setting or a hair dryer.

**Fit R_BLEED**

1. Off. F202 **out** again, C04 and C05 unplugged. Lay the resistor flat across TP304 and TP901, the last two pads of the row, 6.5 mm apart. No polarity. Solder both ends. **No epoxy yet.**
2. Ohms, TP901 to TP304: 95 to 101 kΩ: ____ <!-- 100 k 1 % with the board in parallel, a little less -->
3. Does it empty the dead copper? Set up as in line 5, but with F202 **in**. On, wake, the self-test passes. Then take F202 **out** with the board on, wait 2 s, ask for a close with a second short press. After about 5 s the console prints `open-fuse gate: LOAD+ after each pulse … mV (B+ … mV)`, with eight numbers. **All eight** are under 1,000 mV; the highest: ____. The close is refused with `E_PRE_OPEN`: ____. <!-- bringup-fw.md item on bench check 16: booted with F202 out, P3 fails first and the gate is never reached; pack_core.c:235-238 -->
   - **Why the fuse is in at first:** switched on without it, the self-test already fails, and this number is never printed.
   - No such line, no `E_PRE_OPEN`, and the page says `LOAD+ held up`: the resistor isn't connected. Off, and check its two joints. <!-- pcb 2225 -->
4. Have ops send the pack image again, for the same mark `7.3` or `7.4`, with `LOADP_BLEED` **on**, read back as before. The `settings:` line now says `LOAD+ bleed fitted`: ____

**The pulled fuse**

5. Off. 12 Ω on J204, 91 Ω on J206, shunt on J202, LED plug out, **bench bank on**. F202 **out**. Supply 12.8 V, limit **3 A**, never over 13.2 V. **Orange ring under 1 V before every switch-on below.**
6. **First way, the self-test.** On, wake, wait for the boot text. Press the button short, once: that asks for a close. Write down the code.
7. **Second way, the check itself.** Off. F202 **in**. On, wake, the self-test passes. Now take F202 **out** with the board on, wait 2 s, ask for a close. Write down the code. **Pulling a fuse with the board on is for this bench only, never in the pack.**
8. F202 back in, both clips tight. Orange ring under 1 V, then supply off and on. That clears the fault; don't clear it from the page or the console. Self-test passes. Now lift **one** clip off the fuse's end with a strip of Kapton between them, wait 2 s, ask for a close. Off, strip out, clip back.

| Check | Limit | Reading |
|---|---|---|
| All three times | refused, no steady voltage across the 12 Ω | ____ ____ ____ |
| Code, line 6 (F202 out from the start) | `E_PRE` | ____ |
| Code, line 7 (F202 taken out later) | `E_PRE_OPEN` | ____ |
| Code, line 8 (one clip lifted) | `E_PRE_OPEN` | ____ |

`E_PRE` comes from the self-test, `E_PRE_OPEN` from the check just before closing. Both have to work. `E_PRE` in line 7 or 8 means that check is still untested: that isn't a pass, tell ops. <!-- src: bringup.md 21b (3) -->

**The numbers behind it**

9. Off. F202 in. Bench bank on, orange ring under 1 V. On, wake, the self-test passes. **Now the quick drain across the bank for 20 s, then off:** near full, the program skips the check. Ask for a close. The console prints LOAD+ after each pulse, about 2 s after a close that works. If it prints `open-fuse gate skipped`, nothing was tested: drain longer and ask again. That holds for lines 10 and 11 too.
10. Off, drain, bank off. Now the 470 µF, right way round: **striped side to the black ring**, + to the orange ring, no resistor across it. The same again, with the quick drain on for 3 s. Drain it afterwards too; by itself it takes minutes.
11. The "blown" case. Off, ring drained, F202 still in, 470 µF still on. On, wake, the self-test passes. Then take F202 out, wait 2 s, ask for a close, as in line 3. Off, F202 back in, drain the capacitor. <!-- bringup-fw.md: booted with F202 out the gate is never reached -->
12. **Warm the board to 60 °C** by its own sensor, TH1301, on the pack's page: warm air from 30 cm, slowly. Never above 65 °C: at 70 °C the pack switches off. Repeat lines 9 to 11 at once.

| LOAD+ after a pulse | Limit | At room temperature | At 60 °C |
|---|---|---|---|
| Bank, 4.7 mF | over 3.0 V within 8 pulses; about 1.3 V after the first | ____ | ____ |
| 470 µF | under B+ − 2 V after the first, so under 10.8 V; expect about 8 V | ____ | ____ |
| F202 out, the highest of the eight numbers | **1.5 V at most** | ____ | ____ |

<!-- src: bench-checks.md row 16c, limits restated 24 Dec (13.2 V: 1.3 V and 8.3 V); PC_HOT_BOARD_DC 700 -->
**Any box outside its limit: stop. The contactor isn't closed in the pack until all of them pass.** <!-- bringup.md: "stop: no step 23" -->

**Fix R_BLEED**

13. Only now, with all six numbers good, in the same session: off, let the board cool. Run a small bead of 5-minute epoxy along one long side of R_BLEED. Keep both solder ends free: they are your LOAD+ and GND test points. <!-- src: bms-loose.csv R_BLEED -->

**If it's wrong:** F202 out gives more than 1.5 V: R_BLEED changes to 47 kΩ (not ordered). That's why the epoxy waits. The bank never reaches 3.0 V, or 470 µF jumps above the limit: the firmware agent has to change the pulse length.
**Normal:** with F202 in, the close may end in a fault on this bench, because the 12 Ω isn't a contactor. A `E_PRE_OPEN` with no capacitor on the orange ring is right too.
**Stop if:** the 12 Ω gets steady voltage with F202 out or loose.

![R_BLEED across TP304 and TP901, with the epoxy bead along one long side](fig/rbleed.png)

### 7.39a Gate: does the pack firmware open the outputs when it hangs?
*after bring-up step 21a · 90 min ⚠️ (a guess) · live: 12.8 V on C02, the simulator, both load resistors and the bench bank · needs a scope*

⚠️ **Don't do this step as written.** No oscilloscope will be used. A shorter version is being written: the output must go off by itself, without any timing. <!-- Chris 29 Dec, MB-56 -->

**Why:** when the program hangs, only the processor's own watchdog can still switch the contactor and the charger relay off. 7.31a tested that with the bench program. This tests the program that runs in the pack. ⚠️ It has never run on hardware.

**What it doesn't cover:** a chip that is stuck but still answers its watchdog. Nothing in the firmware opens the contactor then; taking the power away does. <!-- src: runtime-safety.md section 11, open gaps; FW-9 -->

**Have ready**
- The three test images **hang**, **hangint** and **hangpre**, from ops
- The 12 Ω on C04 and the 91 Ω on C05 (from 7.24), instead of the contactor and the relay
- The bench bank with **one end of its five-resistor chain unsoldered**, and the quick drain (from 7.23a). With the chain on, the output falls too fast and the firmware opens for that reason, before the hang comes. <!-- calc: 4.7 mF x 5 k: 1.0 V lost in 1.9 s, X1b limit PC_PRE_DONE_GAP_MV 1000. With R_BLEED 100 k only: 0.05 V in 2 s. Confirmed by the firmware agent (2023) and bringup.md 21b (5) -->

**Tools:** scope with two channels, ×10 probe (not ordered yet; borrow one). A multimeter is too slow.

1. Off. 12 Ω on J204, 91 Ω on J206, shunt on J202, F202 in, bench bank on. C04 goes in before C07 goes in J208. Supply 12.8 V, limit **3 A**. **No contactor, no charger, no cell.**
2. Supply off, only USB in: ops sends **hang** and reads it back. The boot text says `TEST IMAGE, NOT FOR USE`, K1101 fitted, and the list that matches the mark on the board.
3. Scope ground clips on C02's black ring only. **Channel 1 on J202, pin 6:** its last edge is the start of the hang, good to about 10 ms. **Channel 2** on the left end of R801 for the contactor signal, and in runs of its own on the **right** end of R1001 for the relay (its left end is ground). Trigger on channel 2 falling, with **1.5 s before the trigger** on the screen. <!-- pcb 2043 --> Ops shows you the pads. <!-- src: bms.kicad_pcb: R801 pad 1 = GV14_EN, R1001 pad 1 = CHG_RLY_EN, R903 pad 1 = PRE_EN1 -->
4. Orange ring under 1 V. Press the button short. The output comes on. **Hands off.** After about 2 s it hangs by itself. ⚠️ Never run on a board. <!-- firmware 2023 and 2153: wait shortened from 10 s to 2 s, on master since f5a4fbae --> Read the time from channel 1's last edge to channel 2 falling.
5. As soon as the scope has the trace, and **within 60 s**, hold the quick drain across the bank for 20 s, then take it off. The orange ring must then read under 1 V: ____. With the bank still charged, the precharge part of the self-test stays open and the board refuses every press until you drain it. ⚠️ From the firmware's computer model, not measured. **Leave the button alone.** <!-- firmware 2023, corrected by firmware 2134: no weld fault; bringup.md table: 20 s -->
6. Wait until 60 s are over since the hang. Both signals stay low, apart from pulses of at most 50 ms right after the restart. Then press again: it closes. If it refuses, wait a few seconds and press once more: the self-test may just be repeating a part. That run ends in a hang too.
   **Does the processor's memory survive a hang?** Read the console twice, for hang and hangint only: <!-- bench-checks.md 35 (b), pcb 2192 -->
   - **At the start before the hang:** no line `contactor: to be checked`. Switching the supply off counts as a loss of power, so it can be there. Then clear it first: shunt plugged in, mains wire off, contactor output off. **Don't press the button for this:** a press can clear it too, but too late to be stored, and the run then gives a false result. The self-test has just charged the bank, so the orange ring reads over 10 V: ____. Leave it so until the console prints `contactor: charger relay shown open, stored: it may close again`: ____. The page's warning "the pack may have been charging when it switched off" goes away too. Now drain the bank as in line 5, put the mains wire on if this run needs it, and only then press. ⚠️ Not tried on a board. <!-- firmware 2196, 2203 (50f7a84a); pc_lock.c: PC_LOCK_CHECK is cleared with the output off, LOAD+ apart from AC_SENSE for PC_LOCK_SEE_MS -->
   - **After the hang, mains wire off:** no such line. ____ ____
   - **After the hang, mains wire on (line 8):** two lines, `contactor: to be checked …` and `contactor opened while charging …`, which ends in `ff`. ____ ____
   - The first line alone, or the first line with the mains wire off: the memory was lost. That is safe, but tell the firmware agent.
7. Always leave **more than 60 s** between two hangs. Three within 60 s lock the board with `E_BOOT`.
8. The same with **hangint**. Then both once more with mains present, so that the relay is on: join C05's **white** wire to supply +, 12.8 V. The page must show mains. If it doesn't, turn the supply up slowly, **13.2 V at most**, and tell the firmware agent. Take the wire off again afterwards. <!-- firmware 2023: threshold 12.0 V at that wire. It allows 14.4 V, but bringup.md 21b caps B+ at 13.2 V, one supply here -->
9. The same with **hangpre**, channel 2 on R903. It hangs during the precharge, 50 ms after its start. Then once more with channel 2 on the orange ring: it stops rising within 45 ms of the hang, at about 11 V ⚠️ (calculated): ____ <!-- pcb 2043 -->

| Image | Signal low after the hang, at most | Reset reason | Contactor signal | Relay signal | 60 s quiet, then closes again |
|---|---|---|---|---|---|
| hang | 1.1 s | 6 | ____ s | ____ s | ____ |
| hangint | 0.33 s ⚠️ | 5 | ____ s | ____ s | ____ |
| hangpre | 1.1 s, on R903 | 6 | ____ s | not used | precharges: ____ |

<!-- src: firmware agent, 24 Dec: 1.0 s and 0.3 s with 10 % on the watchdog times; runtime-safety.md section 11 -->
**The reset reason must be the one in the table.** `E_DROP` on the console or the page means that the output fell and no hang was tested: that isn't a pass.

**Any box outside its limit: stop. No contactor and no charger is connected to this board in the pack.**

10. Supply off, only USB in: ops sends the **pack image** again, the one that matches the mark `7.3` or `7.4` on the board, reads it back and compares the settings, as in 7.38a: ____
11. Solder the bank's resistor chain back on.

**Check:** all three images inside the limits, and the boot text no longer says `TEST IMAGE`.
**If it's wrong:** a time is too long: copy the scope picture and send it to the firmware agent. No resistor or setting on your side cures it.
**Stop if:** a signal stays high for more than 1.5 s. Switch the supply off. The 12 Ω gets very hot when it stays on.
**A new pack image later:** do this gate again with the test images made from it.

### 7.40 Gate: Wi-Fi, LEDs, and ready for the pack
*60 min · live: 12.8 V on C02 and the simulator, 5 V on the LED board*

**Why:** after this the board disappears into the pack, and its USB socket with it.

1. Off. Nothing on the orange ring, F202 in. C08 between J205 and the LED board's J1, either end.
2. Supply 12.8 V, limit 3 A. On, wake, USB in, console open.
3. Read the boot text and compare with the table.
4. The board makes its own network; it never joins your home Wi-Fi. With your phone join the Wi-Fi `bms-revB` with your password and open `http://192.168.4.1/`.
5. Look at the LED board for 30 s after a press. **It may stay dark**, and that isn't a fault: it shows the charge, and the pack doesn't know it yet. What lights must be clean: no dark pixel in a lit area, nothing flickering.
6. Leave it on for 10 min. Feel the LED board: at most warm.

| Check | Limit | Reading |
|---|---|---|
| Boot text | `selftest`, `fault=E_NONE`, `close allowed: 1` | ____ |
| Wi-Fi line | `AP "bms-revB" up`, and **no** `placeholder password` warning | ____ |
| Page on the phone | loads, four cells near 3.2 V | ____ |
| 5 V at the LED board's J1 and at its far corner | difference under 0.25 V | ____ |
| 7.15 to 7.37 | every box filled in | ____ |
| 7.32, contactor on the scope | passed | ____ |
| 7.28 and 7.38: `load_off`, `rail_3v3`, `shunt_off`, `shunt_gain` | stored (`rail_3v3` only if it was 3300 or more) | ____ |
| 7.39, all six numbers and both refusals | passed, R_BLEED glued | ____ |
| 7.31a and 7.39a, opening time after a crash and a hang | every line inside its limit, right reset reason | ____ |

<!-- src: main.c prints, led/design/bringup.md steps 7 and 9 -->
**Any box outside its limit: stop, and the board stays on the bench.**

**Alarming but normal at the first start:** the board is dark until you press the button. The page says that the charge is unknown, that the insulation monitor isn't calibrated, and shows "Current limit 40 A": that is so after every start. After the contactor opens, the output can stay near pack voltage for minutes: measure, don't assume. The board switches itself off after 10 min open or 60 min closed without a load. **A number above a red E is a real fault.** <!-- src: firmware agent, 24 Dec; pc_idle.h -->
**If it's wrong:** `selftest INCOMPLETE … not_tested=M1,M2`: normal without mains. The LED chain is dark from one pixel on: that pixel or the one before it has a bad joint.
**Stop if:** the console names a fault. Copy it.

The full LED test (each pixel in turn, each colour alone, 15 % white at about 2.0 A) needs a test pattern that no image has yet. ⚠️ Until then this is a look, not a proof.

7. Off. Unplug everything. **The pack image stays on the board.** The bench and OTP images never go into the pack.
8. Keep the simulator, the loads and the bench bank until the pack has run.
9. The splice of C04 to the contactor comes now: 9.24.

---

# Part H: what waits for the pack

These need the finished pack. Sections 11 to 13 have the instructions. <!-- src: bringup.md 22 to 25 -->

- **Step 22, plugs and first wake:** with the strap out, J207, J202, J203, J205, J206, J204 in this order. Then look: J202 to J207 all full, J201 and J208 empty, red and black at GV14 COIL, white and brown at INVERTER. Then the B+ ring and the strap, then the flex into J201, and the button J208 last. The pack image runs its own self-test; the bench console refuses its tests on real cells.
- **Step 22a, precharge with the real inverter,** its remote off and the contactor open. **A hard stop before the first close.**
- **Step 23, first close,** with no load. Only if 7.31a, 7.32, 7.33, 7.39, 7.39a, step 22 and step 22a have all passed.
- **Step 24:** Wi-Fi with the lid closed.
- **Step 25, insulation monitor calibrated** on the healthy pack, then tried with two known faults. **Blocked** until the firmware can store the value and raise the alarm ⚠️. It doesn't hold up the first close, but until then the pack has no insulation alarm. The LED board's alarm test of 7.35a waits with it.
- **Not for the pack at all:** a destructive test on board B, which feeds too much voltage into its 5 V rail. It isn't written out here, and it doesn't hold up the build. Don't improvise it. <!-- src: bench-checks.md I3 -->

J201's 20 matings: write how many are used on a label on the board: ____.
