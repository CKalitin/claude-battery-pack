# 7. Boards and firmware

At the end of this section the sense flex carries its five thermistors, the LED board has its plug and fuse, and the BMS board is soldered, programmed and proven on the bench with no cell anywhere near it. Nothing from sections 8 to 11 has to be finished first, but bench steps 1 and 6 to 21 need the vendor cables C02, C04, C05, C07 and C08 (section 6). Allow about 20 h of work (1,170 min), plus 1 to 2 h of baking for each flex. You can stop after any step, with the supply off and USB unplugged; the one step that can't be undone is 7.26.

**What can hurt you or the board.** Nothing here is above 15 V, so there is no shock risk. The iron, the hot air and three load resistors burn. The board dies from three mistakes: a plug pulled or pushed with power on, a plug in the wrong header, and + and − swapped on the supply. Of all plugs only the button, J208, may be moved live. <!-- src: lanes/pcb/bms/design/bringup.md intro -->

**How the BMS board lies in front of you.** Parts facing up, five black headers along the edge next to you: J202 on the left, then J204, then J203 and J205 side by side at the right end. J206, J207 and the USB-C socket are on the far edge. J208 and the flex connector J201 are on the left edge. The two fuses are at the right. "Left", "right", "near" and "far" mean this view. <!-- src: bms.kicad_pcb rev C1 positions; note J202, J204, J203, J205 = four headers near edge -->

![The BMS board from above, with every header, pin 1, fuse and test pad named](fig/bms_top_named.png)

**When can you do what?**

| Steps | Needs |
|---|---|
| 7.1 to 7.14 | no vendor cable |
| 7.16 to 7.19 (USB only) | no vendor cable |
| 7.15 and everything from 7.20 on | C02; from 7.20 also C07 |
| 7.24 and later | also C04 and C05 |
| 7.32 | the real contactor, C04 and a scope; the only step that needs a scope |
| 7.35 and 7.40 | C08 |
| 7.36, 7.39 and 7.40 | the shunt and C01, which you already have |

Until C02 arrives there is no approved way to power the board from the supply. ⚠️ Clipping onto the test pads would bypass fuse F201, so don't. <!-- src: bringup.md steps 1 and 6 use J203; asked pcb -->

---

# Part A: the flex

### 7.1 Bake the pack flex and solder its five thermistors
*README 1 · 45 min, plus 1 to 2 h in the oven · live: nothing*

**Why:** the flex is polyimide, which soaks up moisture. Under the iron that turns to steam and can blister it. <!-- src: lanes/pcb/flex/hand/README.md step 0 -->

**Have ready**
- [FLEX] ×1 Flex with five sense rings (NextPCB)
- [NTC] ×5 Thermistor 10 k, 0603, NCU18XH103F6SRB (DigiKey)

**Tools:** oven that holds 120 °C and a separate thermometer (not ordered yet; not one you cook in), iron with a fine tip, no-clean flux pen, thin solder, tweezers, Kapton, 10× magnifier (not ordered yet), multimeter.

1. Put the thermometer in the oven. Wait until it holds about 120 °C.
2. Lay the flex flat on a clean metal tray. Bake it for 1 to 2 h. Solder as soon as it has cooled enough to touch.
3. Lay it on the bench with the TH and CUT marks facing up. That is the front.
4. Tape it down with Kapton, no closer than 10 mm to any pad you will solder.
5. Find TH1, beside the ring marked T1. **Leave the empty pair of pads beside each CUT mark empty.** The thin track next to them is the fuse of that wire. Don't bridge, scrape or cut it. <!-- src: flex/hand/README.md "Leave empty" -->
6. Set the iron to about 320 °C. Flux both TH1 pads. Put a little solder on one of them.
7. Hold the thermistor flat with tweezers and melt that pad onto it. Under 3 s. Either way round is right: it has no polarity.
8. Solder the other end. Under 3 s.
9. Touch the first end again, so that it flows properly.
10. Do the same at TH2, TH3, TH4 and TH5.

**Check:** under the magnifier each part lies flat, has a smooth fillet at both ends, and no solder reaches the small via 1.6 mm away.
**If it's wrong:** a part stands up on one end: flux it, heat both ends in turn and press it down. A part is lost or cracked: 15 were bought, 5 go here and 5 on the simulator, so you have 5 spares. <!-- src: parts.csv NTC 15; ⚠️ 320 °C is not checked against Murata's sheet -->
**Stop if:** a pad lifts or the film blisters. Don't use this flex in the pack.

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

### 7.3 Build the cell simulator on a second flex
*bench tool · 60 min, plus 1 to 2 h in the oven · live: nothing*

**Why:** for all bench tests the board has to see four "cells". A spare flex already has the right plug and pinout. Four resistors split the supply voltage into four equal parts. ⚠️ Nobody has tried this yet. <!-- src: bringup.md "Cell simulator" -->

**Have ready**
- [FLEX] ×1 Flex, bare (NextPCB)
- [NTC] ×5 Thermistor 10 k (DigiKey)
- [R1K] ×4 Resistor 1 kΩ (DigiKey)
- Two wires, red and black, about 300 mm each

**Tools:** as in 7.1.

1. Write "SIMULATOR" on this flex in large letters. It must never end up in the pack.
2. Bake it as in 7.1.
3. Solder thermistors at **TH1, TH3, TH4 and TH5**. Leave **TH2 empty** for now: step 7.23 needs one missing thermistor. It must be TH1, TH2 or TH3, because only those three go to the protection chip. <!-- netlist: NTC1 TS1, NTC2 TS3, NTC3 DFETOFF; NTC4/5 to ESP32 only -->
4. Solder one 1 kΩ resistor from ring T1 to ring T2, one from T2 to T3, one from T3 to T4, one from T4 to T5.
5. Solder the black wire to ring T1 and the red wire to ring T5.
6. Tape the whole flex to a piece of cardboard, tail hanging free, so that no ring touches anything.

**Check:** black wire to red wire 4.0 kΩ. T1 to T2, T3, T4: 1.0, 2.0, 3.0 kΩ. All ± 2 %. TH1, TH3, TH4 and TH5 as in 7.2. Contacts 1 to 5 to their rings under 1 Ω each.
**If it's wrong:** one step of the ladder reads 0: a resistor is shorted to its neighbour. Reads open: a dry joint on a ring; the ring takes heat, so hold the iron there longer than on a thermistor.

![The simulator: second flex on cardboard, four resistors from ring to ring, red wire on T5, black on T1](fig/simulator.png)

---

# Part B: the LED board

### 7.4 Solder J1 and F1 on the back
*README 3 · 20 min · live: nothing*

**Have ready**
- [LED] ×1 Front LED board rev C (NextPCB)
- [H205] ×1 Header 4-way 0039300040 (DigiKey), for J1
- [LEDF1] ×1 Fuse 0680H5000-05 (DigiKey), for F1

**Tools:** iron, flux, solder, Kapton, multimeter, soft cloth.

1. Lay the board on a soft cloth, pixels down. Don't press on it. Both parts go on the bare back, at the top corner. <!-- src: led revc fab-notes.md line 13 -->
2. F1: put solder on one of its two pads, slide the fuse in, then solder the other end. It has no polarity.
3. J1: push the header in until it sits flat. Right way round: its nylon pegs fit their holes only one way, and the opening faces off the board edge. Pin 1 has the square pad. ⚠️ I haven't seen the real board: compare with the picture.
4. Solder one pin, check that it still sits flat, then solder the other three.

**Check:** F1 end to end under 1 Ω. J1 pin 3 to pin 4 under 1 Ω: both are ground. <!-- led netlist: GND_IN = F1.1, J1.3, J1.4 -->
**If it's wrong:** F1 reads open: solder its ends again. It is the only one bought.

![Back of the LED board: J1 with pin 1, and F1](fig/led_back.png)

### 7.5 LED board: check it cold, then power it dark
*bench · 25 min · live: 5 V on the LED board*

**Why:** 617 pixels in one chain. A short or swapped pins must show up on a current-limited supply, not on the BMS board.

**Have ready**
- The LED board (from 7.4)
- [R1K] ×1 Resistor 1 kΩ (DigiKey)

**Tools:** bench supply 0 to 15 V, 0 to 6 A with adjustable current limit (not ordered yet), multimeter, four thin wires.

1. Ohms, nothing connected: J1 pin 1 to pin 3. The reading may climb while capacitors charge.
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

**Later, once the BMS runs:** the colour, chain and heat tests need a data signal, and only the BMS board makes one. They are done with the pack firmware in 7.40.

---

# Part C: solder the BMS board

Work on a grounded mat with a wrist strap (not ordered yet). Q1101 and Q1102 withstand 2 kV of static at most. <!-- src: hand-fit-digikey notes; SZNUD3124 HBM 2 kV -->

### 7.6 Relay K1101, by hot air, before anything else
*README 0a · 45 min, practice included · live: nothing*

**Why:** the relay's legs end under its body, only 0.40 mm of each pad shows, so an iron can't reach them. It goes first because hot air would melt the parts and headers around it. Without it the inverter always counts as "on", and the pack can never finish its precharge. <!-- src: bringup.md 0a -->

**Have ready**
- [BMS] ×1 BMS board rev C1 (PCBWay)
- [K1101] ×1 Relay KEMET EE2-5TNUH-L (DigiKey)
- A spare BMS board and the second relay, for practice

**Tools:** hot-air station with adjustable temperature and airflow (not ordered yet; a borrowed one is fine), thermocouple meter (not ordered yet), flux pen, Kapton, tweezers, multimeter.

1. **Practise first** on the spare board with the second relay: steps 2 to 9 below. You need the right air setting before you touch the good board.
2. Find K1101's place: far side, left of the middle, ten pads in two rows of five. **Pin 1 is the far left pad.** <!-- pos.py: K1101 (60.0, 32.1), pin 1 (56.9, 38.4) -->
3. Cover the small parts around it with Kapton.
4. Tape the thermocouple tip to the board right beside the relay's legs. **The limits are for this spot, not for the number on the dial: 240 °C at most, and at most 70 s above 220 °C.** <!-- src: bringup.md 0a, KEMET -->
5. Flux all ten pads. They already carry solder.
6. Place the relay. Right way round: pin 1 mark on the relay to pin 1 on the board. Turned round it still fits, so look twice.
7. Low airflow. Move the nozzle in circles over both rows until the relay sinks by itself.
8. Nudge it lightly with the tweezers. If it swims back into place, all pads are wet.
9. Take the air away. Don't touch it for a minute.

**Check:** count each row from pin 1: the left row toward you is 1, 3, 4, 5, 6; the right row toward you is 12, 10, 9, 8, 7. <!-- pos.py --> Then:

| Check | Limit | Reading |
|---|---|---|
| Pin 1 to pin 12 (set coil) | 160 to 196 Ω | ____ |
| Pin 6 to pin 7 (reset coil) | 160 to 196 Ω | ____ |
| Pin 4 to each other pin except 5 | no short | ____ |
| Pin 5 to each other pin except 4 | no short | ____ |
| All ten legs | shiny fillet, body flat | ____ |

<!-- src: 178 ohm ± 10 %, bringup.md 0a -->
**Do these checks now.** Once Q1101 and Q1102 are on, the coils can't be measured cleanly.
**If it's wrong:** a coil reads open: flux that leg and heat again. Relay the wrong way round: heat until it lifts off freely, clean the pads, start again. Two relays were bought, so after practice you have none left unless the practice one survived.
**Stop if:** the thermocouple passes 240 °C. The relay counts as damaged: measure both coils and use the other one.

Pin 4 to pin 5 may read open or closed. The relay latches, and a knock in the post can flip it.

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
5. Q1001 and Q1002 are left of the relay, Q1001 the farther one. Solder them the same way.

**Check:** read all four marks once more: right of the relay JW6 and JW6, left of it 1D8 and 1D8. No solder bridge between legs.
**If it's wrong:** a part is swapped: heat all three legs with a blob of solder, lift it off, clean the pads, fit a new one. You have two spares of each.

![The four small parts round K1101, with their top marks](fig/q_marks.png)

### 7.8 The seven headers
*README 0a · 50 min · live: nothing*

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
**If it's wrong:** a header sits crooked: reheat its pins one after the other while pushing. A header has to come off: cut it apart and take the pins out one at a time. There are no spare headers.
**Remember:** each header is good for 30 matings. <!-- src: connectors.md, Molex -->

### 7.9 Fuse clips and fuses
*README 0a · 20 min · live: nothing*

**Have ready**
- [CLIP] ×4 Fuse clip Keystone 3517 (DigiKey)
- [F201] ×1 Fuse 5 A, 5 × 20 mm, Schurter 0001.2511 (DigiKey)
- [F202] ×1 Fuse 2 A, 5 × 20 mm, Schurter 0001.2507 (DigiKey)

**Tools:** iron with broad tip, solder, multimeter.

1. The two fuse places lie at the right of the board, from left to right, F201 nearer to you.
2. Put in the clips. Right way round: the small end stops point **outward**, away from the other clip of the pair. Turned inward they block the fuse. <!-- src: fab-notes.md -->
3. Rest an old or spare fuse in each pair, so that both clips line up. Solder one leg of each clip.
4. Take the fuse out. Solder the other legs. Warm the board first at F201's right clip: it sits in solid copper.
5. Let it cool. Read the marking on the metal cap: **F201 is the 5 A one, F202 the 2 A one.** Push them in. Never solder a fuse.

**Check:** each fuse is gripped at both ends and doesn't turn freely. J203 pin 2 to test pad TP301 under 1 Ω: that goes through F201. J203 pin 4 to TP901 under 1 Ω: through F202. <!-- netlist: J203.2 B+ before F201, TP301 +BATT; J203.4 LOAD+, TP901 LOAD_P -->
**If it's wrong:** reads open: take the fuse out and measure it alone. Fuse good: bend the clip slightly together. There are two spare fuses of each rating.

![Fuse clips with their end stops outward](fig/fuse_clips.png)

### 7.10 Mark every plug, then see which wrong headers they fit
*bring-up step 00 · 15 min · live: nothing*

**Why:** the small plugs can enter bigger headers. Pressing the button with its plug in J204 can short the pack through the board, and the inverter plug in J204 puts pack voltage on the inverter. <!-- src: connector-pinout-check.md section 4 -->

**Tools:** labels, marker. Bring every cable that has arrived; repeat for the rest when they come.

1. Put a label on each plug with the number of its header: C01 J202, C02 J203, C04 J204, C08 J205, C05 J206, C06 J207, C07 J208.
2. Nothing powered. Try the 2-way plugs gently in J203, J205, J206 and J202. Try C08's plug in J203, J206 and J202. Try the 6-way plugs in J202. Don't force anything.
3. Try each 2-way plug in the other two 2-way headers. They will fit: only your label protects you there.

| Plug | Went into the wrong header | Latched? |
|---|---|---|
| 2-way | ____ | ____ |
| C08, 4-way | ____ | ____ |
| 6-way | ____ | ____ |

**Check:** every plug carries its number, and each one latches with a click in its own header.
**If it's wrong:** a plug doesn't enter its own header: look into both for a bent pin before pushing harder.

### 7.11 Cut every tail on the underside to 0.7 mm
*README 0a · 30 min · live: nothing*

**Why:** in the pack the inverter's earthed cover is 8.0 mm under this board, and our rule is 7 mm between pack copper and earthed metal. With 0.7 mm tails 7.3 mm is left. Uncut tails would leave only 5.2 mm. Once the board is on its posts you can't get at them. <!-- src: fab-notes.md "Hand-soldering at home" -->

**Tools:** flush cutter, iron, a 0.7 mm gauge (not ordered yet; a strip of 0.7 mm sheet, checked with the caliper, will do), safety glasses.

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

**Tools:** magnifier, multimeter, the pack flex is not needed.

1. Compare the direction of every diode with the picture: D301, D302, D303, D902, D1201 (two ends, bar on one side), D802, D1002 (small, bar), D401, D402, D404, D801, D1001 (three legs). <!-- src: fab-notes.md line 36 -->
2. Find the pin 1 dot of U401 (the big square one at the left) and of U301. Compare with the picture.
3. Look along the legs of U401, U501 (the ESP32 module) and U301 for solder bridges.
4. J201: lift its lever with a fingernail and close it again. It moves freely. No tools.
5. Pull out no fuses. Measure ohms. Black probe on test pad **TP304 (GND)**, red probe as in the table. Wait until the reading stands still.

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

### 7.13 Set up the laptop
*bring-up step 3 · 20 min · live: nothing*

**Why:** the images are built and signed on your server. Do lines 1 to 4 there too: the signing in 7.39 uses the same tool. The laptop only copies them onto the board and shows the console.

**Tools:** laptop with Python 3, a USB-C **data** cable (many only charge; not ordered yet).

1. Open a terminal and type:

```
python3 -m venv ~/bms-tools
source ~/bms-tools/bin/activate
python -m pip install "esptool==4.9.0"
python -m esptool version
```

On Windows the second line is `bms-tools\Scripts\activate`, run from your home folder.

**Check:** the last command prints `4.9.0`. <!-- tested on the server 24 Dec: esptool 4.9.0 installs and prints its version, and brings miniterm -->
**If it's wrong:** "No module named esptool": the second line was skipped in this window. Each new window needs it again.

### 7.14 Build the three images
*bring-up step 3 · 40 min, mostly waiting · live: nothing*

**Why three:** the first can test everything but can't burn the protection chip's permanent memory. The second can, and is used for one step only. The third is what runs in the pack.

| Image | For | Can write the permanent memory |
|---|---|---|
| `bringup` | 7.17 to 7.25 and 7.27 to 7.38 | no |
| `otp` | 7.26 only | yes |
| `pack` | from 7.39 | no |

1. On the server, copy the sources into three folders:

```
cd ~/agents/main-battery/lanes/firmware/fw
export PIO=true
BMS_BUILD=~/bms-build/bringup bash esp/mkbuild.sh bu
BMS_BUILD=~/bms-build/otp bash esp/mkbuild.sh bu
BMS_BUILD=~/bms-build/pack bash esp/mkbuild.sh on
unset PIO
```

2. Set the switches that the script doesn't set:

```
cd ~/bms-build
sed -i 's/^CONFIG_BMS_BRINGUP_OTP=y$/CONFIG_BMS_BRINGUP_OTP=n/' bringup/bu/sdkconfig.defaults
echo CONFIG_BMS_K1101_FITTED=y >> bringup/bu/sdkconfig.defaults
echo CONFIG_BMS_K1101_FITTED=y >> otp/bu/sdkconfig.defaults
```

3. Build the first two, one after the other:

```
cd ~/bms-build/bringup/bu && heavy-run ~/.venvs/pio312/bin/pio run
cd ~/bms-build/otp/bu && heavy-run ~/.venvs/pio312/bin/pio run
```

4. Check that the right one can write the memory:

```
grep BRINGUP_OTP ~/bms-build/*/bu/sdkconfig.bms
```

5. From each folder's `.pio/build/bms`, copy four files to the laptop, into a folder with the image's name: `bootloader.bin`, `partitions.bin`, `ota_data_initial.bin`, `firmware.bin`. Label the second folder **OTP**.

The pack image is built in 7.39, when the shunt's sign is known.

**Check:** both builds end with `SUCCESS`. Step 4 shows `is not set` for `bringup` and `=y` for `otp`. Both images are 993,376 bytes; a build takes 5 to 7 minutes. <!-- built on the server 24 Dec 2026, all three images SUCCESS; never flashed to a board -->
**If it's wrong:** you changed a switch after a build: delete the file `sdkconfig.bms` in that folder and build again, or the old value stays.

---

# Part E: bench bring-up

**The order is not the numbers' order.** Bring-up step 9a comes before 9: the board must prove that it notices a wrong setting before the setting is burned in. Step 1 needs C02 and steps 2 to 5 only USB, so if C02 isn't here yet, start at 7.16 and do 7.15 as soon as it is. <!-- src: bringup.md table; ordering of USB-only steps is this plan's choice --> Step 17a needs the pack image and therefore comes at the end, in 7.39.

**The rules for every step**
- Supply off and USB out before any plug moves. Only J208 may be moved live.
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

**The current limits** below are this plan's choice, except the 50 mA in 7.15: a little above what the step should draw, so that a fault trips the supply first. <!-- only step 1's limit is in bringup.md -->

### 7.15 Bring-up step 1: is it really asleep?
*15 min · live: 12 V between C02's red and black ring · needs C02*

1. Supply off, set to **12.0 V, limit 50 mA**. USB out. J203 plugged, nothing else.
2. Connect the red ring to + and the black ring to −. Switch on. Don't touch the button pads.
3. Black probe on TP304. Red probe on TP301, then TP302, then TP403.

| Check | Limit | Reading |
|---|---|---|
| Supply current | under 1 mA | ____ |
| TP301 (B+) | 12.0 V | ____ |
| TP302 (+5V) | 0 V | ____ |
| TP403 (REG1), far left corner | 0 V ⚠️ | ____ |

**If it's wrong:** +5V and REG1 are up: something woke the chip. Switch off for 10 s and try again without touching the board. More than 1 mA while asleep: look at D301, D902 and the area round U401. <!-- src: bringup.md step 1 -->
**Stop if:** the supply runs into its 50 mA limit.

**Never** connect anything that drives TP403.

### 7.16 Bring-up step 2: USB only, does current leak backward?
*20 min · live: 5 V from USB · no vendor cable*

**Why:** USB must feed only the processor. If it crept into the 5 V rail or the pack side, it could switch on an output with the pack asleep.

1. Supply off and disconnected. All plugs out.
2. Plug in USB-C. Black probe on TP304.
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

### 7.17 Bring-up step 3: program the board over USB
*25 min · live: 5 V from USB · no vendor cable*

1. Laptop, folder `bringup`. With the board unplugged, then plugged in, list the ports: `python -m serial.tools.list_ports`. The one that appears is yours: `/dev/ttyACM0` on Linux, `/dev/cu.usbmodem…` on a Mac, `COM5` or similar on Windows. Use it wherever it says PORT.
2. Type this as one line:

```
python -m esptool --chip esp32s3 --port PORT write_flash --flash_mode dio --flash_freq 80m --flash_size keep 0x0 bootloader.bin 0x8000 partitions.bin 0xf000 ota_data_initial.bin 0x20000 firmware.bin
```

3. Wait for `Hash of data verified.` four times.
4. Open the console:

```
python -m serial.tools.miniterm -e PORT 115200
```

`-e` shows what you type, because the board doesn't echo. Ctrl and ] together closes it.

5. Unplug USB, wait 5 s, plug it in, open the console again. Type `in` and press Enter.

**Check:** the board answers with a line that starts `SNS_GV14`. When it boots it prints a line like `bringup console (…), reset reason 1, OTP build 0. Commands: in adc rd bq-id …`. **OTP build must be 0.** <!-- src: bringup.c boot line; offsets from flasher_args.json; the argument list accepted offline by merge_bin -->
**Type the commands with a space:** `bq id`, although the list prints `bq-id`. A typing mistake answers with `?` and your text, and does nothing.
**If it's wrong:** no port appears: another cable, then the manual way: short TP502 to TP503 with tweezers, touch TP501 to TP503 for a second, let go of TP501, then of TP502. The three pads stand in a column just right of the ESP32: TP501 farthest from you, then TP502, TP503 nearest. Then repeat line 2. <!-- TP501 EN, TP502 IO0, TP503 GND --> The boot line scrolled past before the console opened: that's normal; only the `in` answer counts.

**To send another image later** use the same line 2 in that image's folder. Close the console first.

### 7.18 Bring-up step 4: is every output off?
*10 min · live: 5 V from USB · no vendor cable*

1. USB only. Type `in`.
2. Type `bq st`. The protection chip has no power, so this must fail.

**Check:** `GV14_EN_RB 0` and `button 0`. Press nothing. <!-- bringup.c BU_C_IN --> Copy the whole line: ________________
**If it's wrong:** `GV14_EN_RB 1` means that the contactor's enable line is high. Unplug and don't go on.

### 7.19 Bring-up step 5: USB plugged in hard
*10 min · live: 5 V from USB · no vendor cable*

**Why:** plugging in makes a short voltage spike. The limit at the 3.3 V regulator's input is 6 V; the simulation gives 5.17 V. <!-- src: bringup.md step 5 -->

1. Plug USB in and out five times with a short cable, five times with a long one.
2. After each time measure TP303.
3. With a scope: probe on D303's end with the bar, trigger at 4 V, and read the peak.

**Check:** TP303 at 3.20 to 3.40 V every time. Peak under 6 V, or write "peak not measured": ____
**If it's wrong:** 3.3 V is gone after a plug-in: the regulator is dead. Stop.
The design also asks for this at a weak 4.75 V USB source. You have none, so note "not tested at 4.75 V".

### 7.20 Bring-up step 6: first wake from 12 V
*20 min · live: 12 V between C02's red and black ring · needs C02 and C07*

1. Everything off. J203 and J208 plugged, USB out.
2. Supply **12.0 V, limit 0.3 A**. Switch on. The current stays under 1 mA.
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

1. Supply 12.0 V, 0.3 A. Wake with the button. Plug in USB. Open the console.
2. Type `bq id`.

**Check:** `device number = 30357 [30357..30357] PASS` and `(FULLACCESS)`. ⚠️ 30357 is the chip maker's number for this family; nobody has read it on this board yet. <!-- 0x7695; bringup.md step 7 -->
**If it's wrong:** `FAIL`: the console now refuses every other command until a reset. Switch off, wait 5 s, wake it, try once more. It fails again: copy the output and stop; the chip isn't answering reliably.

**After every sleep or power-off you have to type `bq id` again**, and until 7.26 is done also `bq ram`: both are forgotten.

### 7.22 Bring-up step 8, part 1: plug in the simulator and load the settings
*25 min · live: 12.8 V on C02 and on the simulator's red wire*

**Why:** the settings go into the chip's temporary memory first. Only when everything works with them are they burned in.

1. Supply off, USB out. Set **12.8 V, limit 0.3 A**. That is 3.2 V a cell.
2. Simulator: red wire to supply +, black wire to supply −, at the same clips as C02.
3. J201: lift the lever with a fingernail. Push the tail in squarely until it stops. Right way round: the side printed "THIS SIDE FACES THE BOARD" faces the board, and PIN 1 lies at pin 1. Turn the lever down. Never pull while you close it. <!-- src: flex tail label; connectors.md FH12 bottom contact -->
4. Start a count on paper: J201 is rated for **20 matings**, and each one here costs one. Leave the simulator in from now on. Count: ____
5. Switch on. Wake. USB in. `bq id`, then `bq ram`.
6. Type `bq st`.

**Check:** `simulator check: cells 2-4 rose … simulator`, with each number about 1000 mV and at least 500. Four cells of about 3200 mV. Every settings line ends in `ok`. The last line says `RAM trial: every row read back`. REG2 at the left end of C415 to TP304: 4.5 to 5.5 V: ____ <!-- src: bringup-fw.md rule 4, bringup.md step 8 -->
**If it's wrong:** `cells fitted (simulator only)` or `NOT proven`: a ring of the simulator is open; measure the ladder as in 7.3. A line ends in `MISMATCH`: repeat once, then stop.

![J201: lever up, tail in, lever down, with pin 1](fig/j201_lever.png)

### 7.23 Bring-up step 8, part 2: do the protections trip?
*45 min · live: 12.8 V on C02 and on the simulator*

**Why:** each protection cuts a hardware signal, not a line of software. DDSG allows the contactor, DCHG the charger relay. You measure the signals themselves.

Where: black probe on TP304. **DDSG** is the left pad of R804 (right half of the board). **DCHG** is the left pad of R1003 (left half, below the relay transistors). Their right pads are ground. "High" is about 5 V, "low" about 0 V. <!-- both switch between REG2 and GND, 100 k to GND -->

1. TH2 is still missing on the simulator. Read DCHG. It must be **low**: an open thermistor forbids charging. Reading: ____
2. Off. Unplug J201 (one mating). Solder the last thermistor at TH2. Check it as in 7.2. Plug J201 in again (one more). Count: ____
3. On, wake, `bq id`, `bq ram`. DDSG ____ and DCHG ____: both **high**.
4. Turn the supply slowly down to **10.8 V**. That is 2.70 V a cell; the limit is 2.78 V for 2 s. DDSG goes **low** within a few seconds: ____
5. Turn it down to **10.0 V**: 2.50 V a cell; the limit is 2.60 V for 5 s. After about 5 s the board goes dark. TP302 falls to 0 V: ____
6. Back to 12.8 V. The board stays off. Press the button: it wakes. `bq id` and `bq ram` again.

**Check:** all five readings as written in bold. <!-- limits: bringup.md step 8; the 10.8 V and 10.0 V settings calculated: supply / 4 -->
**If it's wrong:** any of them doesn't trip: copy the output of `bq st` and stop. **Never go on to 7.26.** The list of settings has to be corrected first.
**Normal:** while a protection is active the console answers `ALERT is low` and refuses commands. `bq st` still works.

### 7.24 Bring-up step 9a: does it notice a wrong setting?
*45 min · live: 12.8 V on C02, the simulator and both loads · needs C04 and C05 · comes before step 9*

**Why:** if the 5 V supply of the gate chips were set wrong in the permanent memory, the firmware must refuse to close the contactor. You try that in temporary memory, while it can still be undone.

**Have ready**
- [R12] ×1 Load 12 Ω, 50 W (DigiKey), instead of the contactor coil
- [R91] ×1 Load 91 Ω, 3 W (DigiKey), instead of the relay coil

**Tools:** a metal plate about 100 × 100 mm for the 12 Ω, clip leads, multimeter.

1. Off. Screw the 12 Ω resistor to the metal plate.
2. Clip it between C04's two free ends, red and black. Plug C04 in J204.
3. Clip the 91 Ω between C05's red and blue push-ons. Insulate the free white end. Plug C05 in J206.
4. Supply **12.8 V, limit 2 A**. On, wake, `bq id`, `bq ram`.
5. **A one-time look at relay K1101**, as it left the factory. Meter in ohms across J207, pin 1 to pin 2. Open or closed: ____. Touch TP501 to TP503 briefly: that is a reset. Switch off for 10 s, wake. J207 reads the same after each: ____ ____. You can see this state only now, because every self-test leaves the relay closed.
6. `bq id`, `bq ram`. Meter on volts across the 12 Ω resistor.
7. Type `bq reg2wrong`.
8. Wait 10 s. Type `bq ram`, then `test`.
9. Wait 10 s. Type `reg2 off`, then `test`.
10. Type `reg2 on`.

| After | Must say | Reading |
|---|---|---|
| `bq reg2wrong` | `E_OTP_REG2`, and the 12 Ω never gets a steady voltage | ____ |
| `bq ram` and `test` | `E_NONE` | ____ |
| `reg2 off` and `test` | `E_REG2`, with G3 and C3 both `fail` | ____ |

<!-- src: bringup.md 9a -->
**If it's wrong:** `test` fails with the right settings: look up the failing line in 7.30. `precharge cooling (10 s)`: just wait and repeat. The console is halted: switch off, wake, `bq id`, `bq ram`.
**Hands off:** the 12 Ω resistor takes about 14 W while it is on.
**Stop if:** any of the three answers is different. The firmware has to be fixed before anything is burned in.

![Bench wiring for 7.24 to 7.34: supply, C02, simulator, 12 Ω on C04, 91 Ω on C05](fig/bench_wiring.png)

### 7.25 Gate: before the permanent memory is written
*bring-up step 9 · 10 min · live: nothing yet*

**Why:** the next step can't be undone. A bit, once written, stays. A wrong value means a new board.

| Check | Limit | Reading |
|---|---|---|
| 7.21, chip number | PASS | ____ |
| 7.22, every settings line | `ok` | ____ |
| 7.23, all protections | tripped as written | ____ |
| 7.24, right settings | `E_NONE` | ____ |
| 7.24, both wrong settings | refused as written | ____ |
| Simulator on J201, no cell connected anywhere | yes | ____ |

**Any box outside its limit: stop, and don't write.** Nothing is lost by waiting.

### 7.26 Bring-up step 9: write the permanent memory
*30 min · live: 11.3 V on C02 and the simulator · can't be undone*

**Why 11.3 V:** the chip's maker allows writing only in a window of supply voltage; the firmware enforces 10 to 12 V. <!-- src: bringup-fw.md rule 5; bq76952.md 7.1 -->

1. Off. Take C04 and C05 out. J203, J208 and the simulator stay.
2. USB in. Send the image from the folder **OTP** as in 7.17. Open the console: the boot line says `OTP build 1`.
3. Supply **11.3 V, limit 0.3 A**. On, wake.
4. `bq id`. PASS.
5. `bq ram`. Every line `ok`.
6. `otp check`. Read each line. The last one: `OTP_WR_CHECK byte 0 = 0x80: ok`.
7. Look at the supply once more: 11.3 V. **Don't touch anything until line 8 has answered.**
8. Type `otp write 9236`.
9. When it says `OTP_WRITE: OK (0x80)`, switch the supply off and unplug USB. Leave it off for at least 5 s.
10. **Send the image from the folder `bringup` again** over USB. The boot line says `OTP build 0`. Put the OTP folder away.

**Check:** `OTP_WR_CHECK` 0x80: ____. `OTP_WRITE: OK`: ____. After switching on, waking and `bq id`, type `rd 9236`. It answers `= 0x00FD` ⚠️ or a number ending in FD: ____ <!-- src: bringup.md step 9 readback 0xFD; rd reads 16 bits, so the upper byte may be the next register -->
**If it's wrong:** any gate before line 8 is refused: nothing was written. Read the reason. `B+ not 10-12 V`: set the supply. `no full RAM trial this power-up`: line 5 again.
**Stop if:** `OTP_WRITE` isn't OK. Don't write a second time. Copy everything.

### 7.27 Bring-up step 10: does the chip protect by itself?
*30 min · live: 12.8 V on C02 and the simulator*

**Why:** this is the point of the permanent memory: the protections work even if the processor is dead. So you hold it in reset.

1. Off for at least 5 s. Supply **12.8 V, 0.3 A**. USB out.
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

7. Plug C04 and C05 with their loads back in, supply limit 2 A, wake, USB in, `bq id`. The simulator check must pass again: type `reg2 on` and read the answer: ____

**If the console says `ALERT is low` here:** ⚠️ a possible trap, not proven either way. With the permanent settings the console's own simulator check can trip the over-voltage limit (3.64 V a cell). Switch off, wake, `bq id`, and try once more. Still refused: copy the output and stop; the firmware needs a change, not your board. <!-- COV 72 x 50.6 = 3643 mV, delay ≈ 250 ms, cells rise to ≈ 4.18 V; bringup.c rise_check cov_usable; reported to firmware -->

### 7.28 Bring-up steps 11 and 11b: no output without the 5 V gate supply
*20 min · live: 12.8 V on C02, the simulator and both loads*

**Why:** below 4.5 V the gate transistors would switch on only halfway and burn. So nothing may switch on until that supply is really there.

1. Loads as in 7.24, supply 12.8 V, limit 2 A. Wake, `bq id`.
2. `reg2 off`. Measure REG2 at C415's left end: 0 V.
3. Meter across the 12 Ω. Type `out gv14`. Then meter across the 91 Ω, `out rly`. Each output switches itself off after 5 s.
4. `reg2 on`. Measure REG2: 4.5 to 5.5 V. Repeat line 3.
5. Wait until both loads are at 0 V, then type `off`. The board goes dark. The console refuses `off` while an output is on.

| State | 12 Ω | 91 Ω | Reading |
|---|---|---|---|
| REG2 off | 0 V | 0 V | ____ ____ |
| REG2 on | about 12.8 V for 5 s | about 12.8 V for 5 s | ____ ____ |
| After `off` | 0 V | 0 V | ____ ____ |

<!-- src: bringup.md 11, 11b; I1, I2, I4 -->
**Stop if:** either load gets voltage while REG2 is 0 V. **Reject the board:** a hidden bridge feeds the gates.

### 7.29 Bring-up step 12: the thermistors
*15 min · live: 12.8 V on C02 and the simulator*

**Why:** they decide whether the pack may charge. A cold solder joint shows here as a wrong temperature.

1. Let the board and the simulator lie side by side for 15 min. Write down the room temperature: ____ °C.
2. Type `ntc`.
3. Compare the millivolts of TH1301, NTC4 and NTC5 with the table in 7.2, **not with the console's PASS or FAIL**: the console assumes 25 °C.

| Check | Limit | Reading |
|---|---|---|
| TH1301, NTC4, NTC5 | table value for your room, ± 0.03 V | ____ ____ ____ |
| BQ TS1, TS3, DFETOFF (tenths of a degree: 206 is 20.6 °C) | room minus 2.4 °C, ± 2 °C | ____ ____ ____ |

<!-- src: bringup.md step 12 -->
**If it's wrong:** about 3.3 V is an open thermistor, 0 V a short. TH1301 is on the board itself and warms up with it: measure soon after switching on.

### 7.30 Bring-up step 13: loads on, and the full self-test
*15 min · live: 12.8 V on C02, the simulator and both load resistors*

**Why:** the same test runs in the pack at every start. Here it runs for the first time with the permanent settings.

1. Loads, simulator and supply as in 7.24. On, wake.
2. `bq id`, then `test`.

**Check:** the answer contains `"fault":"E_NONE"` and `"latched":false`. B0, B1a, B1, B2, G0 to G4, C0 to C4, B1b, P1, P2, P3, P4 and V1 say `pass`. M1 and M2 say `not_tested`, which is right here. <!-- src: selftest.c, ST_CHECKS -->
**If it's wrong:** a G line fails: C04, the 12 Ω or its clips. A C line: C05 or the 91 Ω. B2: a thermistor. V1: relay K1101 or Q1101 and Q1102. A P line right after another test: the orange ring may still hold charge; wait until it is under 1 V and repeat. Copy the whole answer in every case.

### 7.31 Bring-up step 14: precharge
*30 min · live: 12.8 V on C02, up to 12.8 V on the orange LOAD+ ring*

**Why:** before the contactor closes, the inverter's empty capacitors are filled slowly through resistor R911. The real bus is stood in for by one large capacitor.

**Have ready**
- [C47] ×1 Capacitor 4.7 mF, 25 V (DigiKey)
- [R1K] ×1 Resistor 1 kΩ (DigiKey)

1. Off. Measure R911, the big wired resistor: 10 Ω: ____
2. Capacitor: **the striped side is −.** + to the orange ring, − to the black ring. Backward it can burst. Glasses on.
3. 1 kΩ across the capacitor. It empties it in about 25 s. <!-- calc 5 x 4.7 mF x 1 k = 23.5 s -->
4. Supply 12.8 V, limit 2 A. On, wake, `bq id`.
5. Type `pre`.
6. Wait 30 s. Type `pre static`.

| Check | Limit | Reading |
|---|---|---|
| `LOAD+ below B+ at 500 ms` | 0 to 1000 mV, PASS | ____ |
| `LOAD+ pump static mV` | 0 to 100, PASS | ____ |
| Peak current, calculated: 12.8 V divided by R911 | 1.2 to 1.6 A | ____ |
| R911 right after, thermocouple on it | under 60 °C | ____ |

<!-- src: bringup.md step 14 -->
**If it's wrong:** `STOP: step 14 failed`: is the capacitor the right way round, is F202 in, is the 1 kΩ really 1 kΩ? Then switch off and on; the console is halted until then.
**Stop if:** R911 smokes or stays hot. It takes 21 W if it is ever driven steadily.
7. Off. **Wait until the orange ring reads under 1 V**, then take the capacitor off.

### 7.32 Bring-up step 15: the real contactor and its kick
*60 min · live: 12.8 V on C02, the simulator and the contactor's coil · needs a scope*

**Why:** when a coil is switched off it kicks. The transistor stands 100 V, and the clamp inside the contactor is only a listed value. Measure it once, before the contactor sits in the pack. <!-- src: bringup.md scope note; limit B+ + 80 V. ⚠️ 100 V rating of Q801/Q802 -->

**Have ready**
- The contactor GV141BAX (its count is in section 8)
- [R1K] ×1 Resistor 1 kΩ (DigiKey)

**Tools:** scope of about 1 MHz or more, ×10 probe rated for at least 100 V (not ordered yet; borrow one), multimeter.

1. First with the 12 Ω still on C04: `out gv14`. The 12 Ω gets 12.8 V for 5 s, then 0 V. That it stays off with either signal missing is what G1 and G2 in the self-test have shown.
2. Off. Take the 12 Ω off. Clip C04 **red to the coil's red lead (+), black to its black lead (−)**. The coil has a polarity: read the marking on the contactor. Nothing on its two big studs yet.
3. Probe tip on C04's **black** wire (X2). Probe ground clip on C02's black ring. Probe and scope both set to ×10.
4. Scope: 20 V a division, 1 ms a division, trigger on a rising edge at 25 V, single shot.
5. Supply **12.8 V, limit 6 A**: the coil pulls up to 3.9 A for 75 ms. <!-- src: GV141 sheet, contactor-mounting -->
6. On, wake, `bq id`, `out gv14`. It clacks. After 5 s it opens, and the scope triggers.
7. Write down the peak. Do it three times.
8. Now time the opening. Off. 1 kΩ from supply + to stud A1; stud A2 to supply −. Second probe on A1. Trigger as before. `out gv14` again.
9. Read the time from X2 rising to A1 rising.

| Check | Limit | Reading |
|---|---|---|
| Highest voltage on X2, three times | at most B+ + 80 V, so 92.8 V; expect about 55 V above B+ | ____ ____ ____ |
| Coil release to contacts open | maker says 12 ms at most; the pack limit is 25 ms ⚠️ | ____ |

**If it's wrong:** it doesn't clack: the supply sagged into its limit, or red and black are swapped. The scope shows nothing: trigger level or the ×10 setting.
**Stop if:** the peak is above 92.8 V. The contactor stays off this board.

![Contactor on the bench: C04 to the coil, probe on X2, ground clip on the black ring](fig/scope_x2.png)

### 7.33 Bring-up step 16: charger relay output and mains sense
*25 min · live: 12.8 V on C02 and the 91 Ω; later only 5 V from USB*

**Why:** AC_SENSE tells the board that the charger is plugged in. Two voltages catch a wrong resistor that one would miss.

1. 91 Ω on C05 as in 7.24, supply on C02 at 12.8 V, 2 A, wake, `bq id`, `out rly`: 12.8 V across it for 5 s, then 0 V: ____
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

1. Supply back on C02 as before, 12.8 V, 2 A. On, wake, `bq id`.
2. Type `inv 1000`. It clicks for about a minute.
3. Meter in ohms on J207, pin 1 to pin 2: closed. This is "inverter off".
4. Touch TP501 to TP503 for a second. Measure again. Switch off for 10 s, wake, measure again.

| Check | Limit | Reading |
|---|---|---|
| `inverter remote: 1000 pulses` | 0 mismatches, PASS | ____ |
| J207 after `inv` | under 1 Ω | ____ |
| After reset, and after power-off | unchanged | ____ ____ |

<!-- src: bringup.md step 17; h_inv: off = SET = shorted -->
**If it's wrong:** mismatches: K1101's legs 8 and 9 or Q1101 and Q1102. The state flips by itself: stop; a stray pulse reaches the coil.

### 7.35 Bring-up step 18: LED supply
*25 min · live: 12.8 V on C02, 5 V on C08 · needs C08*

**Have ready**
- [R47] ×1 Load 4.7 Ω, 10 W (DigiKey)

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

### 7.36 Bring-up step 19: the shunt and its sign
*35 min · live: 12.8 V on C02; about 1 A through the shunt*

**Why:** the board must know which direction is discharge. No drawing of the shunt says it, so you find out.

**Have ready**
- The Tesla shunt and its cable C01 (you have both)

1. Off. Decide which end of the shunt will face the cells. If the power bay is already built, it is the end that goes to the pack's −. Stick tape on it: **CELLS**.
2. C01 into J202 and onto the shunt.
3. Supply 12.8 V, limit 2 A. On, wake, `bq id`. Type `shunt` three times, no current through the shunt. Average the **raw** numbers and store them as in 7.38, second row.
4. Off. Current path, in this order: supply + to the 12 Ω, the 12 Ω to the shunt's **other** end, the CELLS end to supply −. The board stays on the same supply. That is the direction of discharge. <!-- discharge current returns from the load into pack minus: load end to cell end -->
5. On, wake, `bq id`, `shunt`.

| Check | Limit | Reading |
|---|---|---|
| Frames | 20 of 20 say `frame`, none `no frame` | ____ |
| Raw reading with no current, average | within ± 300 mA | ____ |
| Raw reading with current, minus the line above | about 1070 mA in size | ____ |
| Its sign | plus or minus | ____ |
| `OC` with no current | 0 or 1, write it down | ____ |

<!-- calc 12.8/12 = 1.07 A; steps of about 50 mA -->
**Plus:** the shunt sign in 7.39 is 1. **Minus:** it is −1. **Keep the tape on the shunt.** Fitted the other way round later, the pack counts backward.
**If it's wrong:** `no frame`: C01 is unplugged, or its yellow, green and blue wires are mixed up.

![Shunt on the bench: 12 Ω in series, current entering at the load end, CELLS tape](fig/shunt_sign.png)

### 7.37 Bring-up steps 20 and 21: insulation monitor, then sleep current
*45 min · live: 12.8 V on C02 and the simulator*

**Step 20: insulation monitor.** It watches for a leak from the pack to the case. Here you only check that it reacts.

**Have ready**
- [R2M2] ×1 Resistor 2.2 MΩ (DigiKey)

1. All loads off. On, wake, `bq id`. Run the laptop on its battery, charger unplugged, so that it adds no path to earth. Type `imd`: ____ mV. Expect about 400 mV.
2. 2.2 MΩ from the chassis ring H201 to simulator ring T2. `imd`: ____ mV. Calculated: about 370 mV.
3. The same to ring T3. `imd`: ____ mV. Calculated: about 490 mV.
4. Take the resistor off.

<!-- calc at 12.8 V with nominal parts; nominal ratio 0.3125 -->
**Check:** the three readings differ clearly, second below first, third above it.
**Nothing is stored now.** The firmware accepts only 0 for this value so far, and it has to be measured in the finished pack anyway. The insulation alarm stays off until then. <!-- st_cal.c imd_r0 range 0..0; bringup.md 22a -->

**Step 21: sleep current.** It decides how long the pack can stand on a shelf.

5. Everything off, USB out. Leave only J203, J201 and J208 plugged.
6. Put the meter, on its microamp range, **between supply + and C02's red ring only**. The simulator's red wire stays directly on supply +, because its resistors alone take 3.2 mA.
7. Bridge the meter with a clip lead. On, wake, USB in, console, `off`. The board goes dark. USB out.
8. Now take the bridge off and read.

**Check:** about 10 µA at most ⚠️, at about 25 °C: ____ <!-- bringup.md step 21; 11 µA datasheet-maximum sum -->
**If it's wrong:** milliamps: the board is awake, or USB is still in. 20 µA or more, steadily: a leak; clean flux residue off with isopropyl, dry it, measure again.
**Before you press the button again, put the bridge back on**, or the meter's fuse blows.

---

# Part F: values to store

### 7.38 Calibration values
*20 min in all, spread over the steps · live: as in the step it belongs to*

**Why:** the pack image reads these from the board's memory. They survive a new image, because the storage area isn't touched by the four files you send.

Outputs off. Type `cal NAME=NUMBER`, for example `cal rail_3v3=3312`. `cal show` lists everything. `cal NAME=clear` goes back to the default.

| Name | When | What to type | Allowed | Stored |
|---|---|---|---|---|
| `rail_3v3` | after 7.20 | TP303 in mV. Below 3300: store nothing | 3300 to 3350 | ____ |
| `shunt_off` | in 7.36 | average raw mA of three `shunt` runs, no current | −300 to 300 | ____ |
| `shunt_gain` | not yet | needs 10 A or more and a reference shunt of 0.5 % (not ordered yet). Leave the default | 970000 to 1030000 | default |
| `ntc_off` | in the closed pack, after at least 1 h at rest | air minus TH1301, in tenths of a degree. For the display only | −150 to 150 | later |
| `imd_r0` | in the finished pack | only 0 is accepted for now | 0 | later |

<!-- src: st_cal.c CAL_FIELDS; bringup-fw.md calibration checklist -->
**Check:** the board answers `cal: rail_3v3 saved`, and `cal show` lists it without `default` after a power-off.
**If it's wrong:** a number is refused: it is outside the allowed range. Look for the cause; never trim the number to fit.

---

# Part G: the pack image

### 7.39 Bring-up step 17a: pack image, R_BLEED and the pulled fuse
*75 min · live: 12.8 V on C02 and the simulator, up to 12.8 V on the orange ring*

**Why:** with F202 blown or a clip loose, the precharge does nothing, and the contactor would close onto empty capacitors. The firmware must notice and refuse. This has to pass before the contactor ever closes with the inverter connected. <!-- src: bringup.md 17a, bench check 16 -->

**Have ready**
- [RBLEED] ×1 Resistor 100 kΩ, size 2512, RC2512FK-07100KL (DigiKey)
- The 4.7 mF capacitor and the 1 kΩ (from 7.31), shunt, 12 Ω, 91 Ω

**Tools:** iron, 5-minute epoxy, multimeter.

1. Off. Lay the resistor flat across TP304 and TP901, the last two pads of the row, 6.5 mm apart. No polarity. Solder both ends. **No epoxy yet.**
2. Ohms, TP901 to TP304: 95 to 101 kΩ: ____ <!-- 100 k 1 % with the board in parallel, a little less -->
3. On the server, set the pack switches. Type −1 instead of 1 if 7.36 gave a minus:

```
cd ~/bms-build/pack/on
echo CONFIG_BMS_K1101_FITTED=y >> sdkconfig.defaults
echo CONFIG_BMS_LOADP_BLEED=y >> sdkconfig.defaults
echo CONFIG_BMS_SHUNT_SIGN=1 >> sdkconfig.defaults
rm -f sdkconfig.bms
~/.venvs/pio312/bin/pio run -t menuconfig
```

4. In the menu type your own **Wi-Fi password** (8 to 63 characters) and **website password** (16 to 64 characters). Save and leave. Don't put either in a file that gets shared.
5. Build and sign. The build ends with `SUCCESS`, the signing with `right key PASS, wrong key rejected, unsigned rejected`:

```
heavy-run ~/.venvs/pio312/bin/pio run
source ~/bms-tools/bin/activate
bash ~/agents/main-battery/lanes/firmware/fw/esp/sign_fw.sh .pio/build/bms/firmware.bin
```

6. Copy the same four files to the laptop, but take **`firmware_signed.bin`** instead of `firmware.bin`. An unsigned image runs too, but then refuses every later update over Wi-Fi, and in the closed pack USB is out of reach. <!-- IDF: trusted digests come from the running app's own signature block; read in the IDF source, not tested -->
7. Send it as in 7.17, with `0x20000 firmware_signed.bin` at the end.
8. Off. Everything as in 7.24, plus the shunt on J202 and the capacitor with its 1 kΩ on the orange ring as in 7.31. LED plug out. Supply 12.8 V, limit 2 A.
9. **First with F202 in.** Wake. Read the boot text: `selftest`, then `close allowed: 1`.
10. **Now the test.** Off. Wait until the orange ring is under 1 V. **Pull F202.** On, wake, wait for the boot text, then a second short press on the button.
11. Off. F202 back in. Now lift one of its clips off the fuse end with a strip of Kapton between them. Repeat line 10. Off, strip out.

| Check | Limit | Reading |
|---|---|---|
| Boot with F202 in | `close allowed: 1` | ____ |
| F202 out, close asked | refused; no 12.8 V across the 12 Ω. Expect `core fault E_PRE_OPEN` | ____ |
| Loose clip, close asked | the same | ____ |

**Stop if:** the 12 Ω gets steady voltage with F202 out. The inverter must not be connected.
**If it's wrong:** `close allowed: 0` with F202 in: the line above it names the check that failed.
**Normal:** with F202 in, a close request may end in a fault on this bench, because the 12 Ω isn't a contactor.

**The epoxy waits.** ⚠️ The design wants two more numbers before the resistor is fixed: the orange ring's voltage right after one 10 ms pulse, with F202 in (2.5 V or more) and out (1.5 V or less). If the second one fails, the resistor changes to 47 kΩ. No image prints these numbers yet. Leave it soldered, without epoxy, until the firmware does. Then run a small bead of 5-minute epoxy along one long side and keep both solder ends free: they are your LOAD+ and GND test points. <!-- src: bench check 16c; bms-loose.csv R_BLEED -->

![R_BLEED across TP304 and TP901, with the epoxy bead along one long side](fig/rbleed.png)

### 7.40 Pack image: Wi-Fi, LEDs, and ready for the pack
*45 min · live: 12.8 V on C02 and the simulator, 5 V on the LED board*

1. Off. Capacitor off the orange ring once it is under 1 V. C08 between J205 and the LED board's J1.
2. Supply 12.8 V, limit 3 A. On, wake, USB in, console open.
3. Read the boot text and compare with the table.
4. With your phone join the Wi-Fi `bms-revB` with your password and open `http://192.168.4.1/`.
5. Look at the LED board: colours clean, no dark pixel in the middle of a lit area, nothing flickering.
6. Leave it for 10 min with a fan on it. Feel the LED board: warm, not hot.

| Check | Limit | Reading |
|---|---|---|
| Boot text | `selftest`, `fault=E_NONE`, `close allowed: 1` | ____ |
| Wi-Fi line | `AP "bms-revB" up`, and **no** `placeholder password` warning | ____ |
| Page on the phone | loads, four cells near 3.2 V | ____ |
| 5 V at J1 and at the far corner | difference under 0.25 V | ____ |

<!-- src: main.c prints, led/design/bringup.md steps 7 and 9 -->
**If it's wrong:** `selftest INCOMPLETE … not_tested=M1,M2`: normal without mains. The LED chain is dark from one pixel on: that pixel or the one before it has a bad joint.
**Stop if:** the console names a fault. Copy it.

The full LED test (each pixel in turn, each colour alone, 15 % white at about 2.0 A) needs a test pattern that no image has yet. ⚠️ Until then this is a look, not a proof.

7. Off. Unplug everything. **The pack image stays on the board.** From now on don't send the other two.
8. Keep the simulator, the loads and the 4.7 mF capacitor until the pack has run.

---

# Part H: what waits for the pack

These need the finished pack. Section 13 has the instructions. <!-- src: bringup.md 22 to 24 -->

- **Step 22:** plugs in the pack's order: J202 to J207 first, then the flex into J201, the button J208 last. Cells read-only, then the self-test.
- **Step 22a:** insulation monitor calibrated on the healthy pack.
- **Checks 16a (b) and 16b:** precharge with the real inverter, before the first close with it connected.
- **Step 23:** first close of the contactor, with no load.
- **Step 24:** Wi-Fi with the lid closed.

J201's 20 matings: write how many are used on a label on the board: ____.
