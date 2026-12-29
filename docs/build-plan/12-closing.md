## 12. Closing: fuse, first close, earth test, lid

At the end of this section the pack is shut, its mains wiring is tested, and nothing has been plugged into a wall yet. Before you start, sections 5 to 11 must be finished: module in the case, decks and power bay in, every lead and J2 to J7 plugged, and the board through its bench tests (section 7). The lid's mains cables must be finished too, C15 and C16 with every ring and joint on them (6.26 to 6.28): **nothing is soldered or crimped at the pack.** <!-- src: README step 17 --> Hands-on it is about 12 h 45 min; 35 min of it, 12.11 and 12.12, are at the bench. That's three or four evenings, plus one wait of 24 h. You can stop safely in two places: after 12.7 (board off, strap may stay in), and after 12.18 (strap out, which is where the 24 h wait falls).

<!-- src: whole section: versions/v17-option-d/README.md steps 15, 15-J1, 15-P, 15a, 16, 17 (a) to (k), 18; bringup.md steps 22 and 23. Times are the writer's estimates -->

**Words used here**
- **Strap:** the copper Z-strap from the main fuse to the contactor. It is the pack's service disconnect.
- **B+ ring:** the red wire's ring on cable C02. It feeds the control board.
- **J1:** the flex from the cells into the control board. **J8:** the lid button's plug.
- **Front stud:** the M4 earth stud on the front plate. **Lid stud:** the M4 earth stud inside the lid. It carries four earth rings under one nut.
- **Pack minus:** the node A nut, where the black ring of C02 sits. **5191 stud:** the top stud of the main fuse block.

### The five states, step by step

Look at this table at the start of each step. If the pack isn't in the state of the line before, find out why first.

| After step | Contactor | Board | Strap and B+ ring | J1 | Wall cord |
|---|---|---|---|---|---|
| start, 12.1, 12.2 | open | off | out, ring in Kapton | out, Kapton on its fingers | out |
| 12.3 | open | off | **in** | out | out |
| 12.4 | open | off | in | **in** | out |
| 12.5 | open | **on** | in | in | out |
| 12.6 | **closed** | on | in | in | out |
| 12.7 | **open** | **off** | in | in | out |
| 12.8, 12.9 | open | off | in | in | out |
| 12.10 to 12.20 | open | off | **out**, ring in Kapton | **out** | out |
| 12.21 | open | off | **in** | **in**, after the strap | out |
| 12.22 to 12.27 | open | off | in | in | out |

J8 is in from 12.4 to 12.7, out from 12.7 to 12.25, then in for good. In 12.16 to 12.18 the wall cord's plug sits in the pack's own **outlet** as a test lead. It is never in a wall in this section.

**The rule for J1:** J1 is out whenever the strap or the B+ ring goes on, and goes in after them. The first touch of B+ can pull the board's cell inputs to about −1.3 V, and their limit is −0.3 V. ⚠️ That is a simulation with an estimated wire inductance. <!-- src: README 15-J1; bringup.md step 22 --> Taking the strap out with J1 in is safe, with the contactor open and the board off. J1 is rated for 20 matings. This section uses two. Keep a tally on the record sheet.

### 12.1 Gate: before the main fuse goes in
*README 15 · 40 min · live: both pack bars, and the main fuse block's base with its M10 nut, about 13 V, no fuse*

**Why:** after 12.3 there is energy behind every joint made in sections 9 and 11. This is the last moment to find a wrong one for free.

**Tools:** multimeter, glasses, taped tools only. Rings and watch off.

Red lead in the V socket for the voltage lines. For the resistance lines, measure voltage first: only use the ohm range where the voltage reads 0 V.

| Check | How | Limit | Reading |
|---|---|---|---|
| Module voltage, + pack bar to − pack bar | red on the main fuse block's M10 nut (lift the Kapton's edge), black on pack minus | 12.0 to 13.6 V ⚠️ my window for resting cells | `reading ____ V` |
| **G10 key beside the main fuse block** | look down between the block and the in-bar, and push the key with a plastic stick | it stands in its slot along the whole block and doesn't tip; at least 5 mm from the block's foot to the in-bar. **No key: stop, no fuse** <!-- src: bay17.g10_key; worst_gaps17.py --> | `done ____`, `____ mm` |
| Fuse seat stud is dead | red on the 5191 stud, black on pack minus | 0 V <!-- src: README 8: "isolated stud design" --> | `reading ____ V` |
| DC outlet is dead | red on the SB175 contact marked +, black on the one marked − | under 1 V <!-- src: selftest.c P1, LOAD+ under 1.0 V --> | `reading ____ V` |
| Strap foot is not joined to the SB175 | ohms, strap foot bolt to the SB175 contact marked + | no beep: the contactor is open | `reading ____ Ω` |
| 5191 stud is not joined to minus | ohms, 5191 stud to pack minus | no beep | `reading ____ Ω` |
| **+ pack bar against the shell** | volts, M10 nut to the front stud | wanders; not a steady full pack voltage <!-- src: 11.23: insulation monitor and LED ground pull the shell weakly toward pack minus --> | `reading ____ V` |
| **− pack bar against the shell** | volts, front stud to pack minus | wanders; not a steady full pack voltage | `reading ____ V` |
| **Inverter's DC polarity, by eye** | follow both red leads from the inverter to the 50 A stud, both black ones to pack minus's side. At the inverter: red housings on its red (+) contacts, black on its black (−) | red to red, black to black, all four | `done ____` |
| **Inverter's DC polarity, by meter** | volts range first: 0 V. Then ohms: 50 A stud to a red inverter housing's metal, from the wire side; pack minus to a black one | beep, beep; red to black: no steady beep | `____ / ____ / ____` |
| **Charger's DC polarity** | nothing reaches its screws any more. Read your two readings from 11.4, line 1 | red to V+ and black to V−, both under 1 Ω <!-- src: 11.4 line 1 --> | `done ____` |
| Charger's leads not swapped at the far end | ohms: the red wire's push-on at relay pin 30 to pack minus; the black ring is on node B | not a steady beep | `reading ____ Ω` |
| J2 to J7 plugged and latched | tug each housing | all six hold | `done ____` |
| **Label against the board's print** | read each: SHUNT, PACK, GV14 COIL, LED BOARD, CHG RELAY, INVERTER. Red and black go to GV14 COIL, **white and brown go to INVERTER** | six matches, only J1 and J8 empty | `done ____` |
| Supply plug and relay plug, by meter | your gate table in 11.19, all eleven boxes, and the relay's three in 11.20. No ring of the supply cable moved since | all inside | `done ____` |
| **Thin rings** | look: main fuse block's top stud, and the main − joint (node A) | **none** on the top stud yet; on the main − joint only the board's **black** one <!-- src: pin-check-AH section 1; 11.10 --> | `done ____` |
| J1 out, Kapton on its fingers | look | yes | `done ____` |
| B+ ring wrapped in Kapton | look | yes | `done ____` |
| Stripes on every nut below | contactor, node A, node B, 2151, 5191 | none missing, none broken | `done ____` |

**Three meter readings once more.** You took them in 11.18 to 11.20. They come back here because one ring in the wrong place is a fire as soon as the fuse is in. With J1, the strap and the B+ ring off, both plugs are dead. **Only one plug out at a time:** J3 and J6 are the same size. Volts to pack minus first, under 1 V, then ohms.

1. Pull J3 (red, orange, black) and measure at its contacts, from the front.

| J3's wire | To | Limit | Reading |
|---|---|---|---|
| **black** | the nut of the main − joint | under 1 Ω | `reading ____ Ω` |
| **black** | the main fuse block's top stud | open | `reading ____ Ω` |
| orange | the 50 A stud of the double fuse block | under 1 Ω | `reading ____ Ω` |
| red | its own loose ring, through a lifted corner of the Kapton | under 1 Ω | `reading ____ Ω` |
| any wire | any other wire of the plug | no steady short; orange to black may climb slowly | `reading ____ Ω` |

2. J3 back in, until it clicks. Tug. Pull J6 (red, blue, white).

| J6's wires | Limit | Reading |
|---|---|---|
| red to blue | about 90 Ω, the relay's coil | `reading ____ Ω` |
| white to red | open | `reading ____ Ω` |
| white to blue | open | `reading ____ Ω` |

3. J6 back in, until it clicks. Tug.
4. 50 A stud to node B's nut, for 10 s: `reading ____ Ω`. It may start low and climb, because the inverter's capacitors charge. **A steady 0 Ω:** a red and a black plug are swapped at the inverter, or a red ring is on node B.

<!-- src: pin-check-AH section 1, readings 1 to 3; 1 V and 10 s are ours -->

**Any box outside its limit: stop, and leave the fuse in its box.** Nothing has to come off to stop here.

**Why polarity gets three lines:** the inverter's red and black plugs have the same shape, so a swap fits. Turned round, the fuses inside the inverter blow and it goes back to the maker. The charger blows its internal fuse too. <!-- src: NTS-400P manual reverse polarity; NPB-360-SPEC protection "By internal fuse open"; pin-check-AH section 4 --> Counting full plugs isn't enough either: the coil's plug and the inverter's remote plug fit each other's place, and that puts up to 14.6 V on the inverter's remote input. <!-- src: pin-check-AH sections 1 and 3 -->

**If it's wrong:**
- 5191 stud reads pack voltage: something bridges the fuse seat, or the block is stacked wrongly. Look under the Kapton.
- Red and black swapped at the inverter: swap them now, all is dead there. Then measure again.
- SB175 beeps to the strap foot: the contactor is closed or welded. Pull J4, the coil plug, and measure again.
- Case reads a steady 13 V to one side: a bare spot touches metal. Find it before going on. 

### 12.2 Strap and in-bar: insulate
*README 15 · 20 min · live: as in 12.1; the strap itself is on the bench*

**Why:** a short right behind the main fuse could reach about 11.6 to 11.9 kA. The fuse is rated to break 10 kA at 14 V. So the insulation on this copper is the protection, not the fuse. ⚠️ The current is an estimate. <!-- src: docs/fuses.md section 7 and R1 -->

**Have ready**
- [X21] ×1 Z-strap (SendCutSend)
- Kapton tape, 1/2 inch (you have it)

**Tools:** scissors, alcohol, lint-free wipe.

1. Lay the strap on the bench. Find its two contact faces: the area round the big hole (goes on the fuse stud, M8) and the area round the small hole (the foot, goes on the M6 bolt).
2. Wipe the whole strap with alcohol. Touch it only by the middle from now on.
3. Wrap the straight run between the two contact faces in Kapton, half overlapped, two layers, edges included. Press the tape down at the edges.
4. Leave both contact faces bare on both sides, as far as the fuse, ring, disc or nut reaches.
5. On the pack: find the contactor's in-bar, the copper from the strap foot to the contactor's A1 stud. Lay Kapton along its top. Leave the strap foot's landing spot bare.
6. The Kapton over the A1 nut from section 9 stays. Look that it's whole.

The heat-shrink in the orders is too narrow for this strap: 3/8 inch goes round 30 mm at most, and the strap is about 36 mm round. Kapton is the way. <!-- src: strap run 15 mm x 3.175 mm: README copper table (48 mm2 at 1/8 inch); 2 x (15 + 3.2) = 36 mm; pi x 9.5 = 30 mm -->

**Check:** meter on continuity, one probe on a contact face, drag the other along the wrapped run and over its edges: no beep.
**If it's wrong:** a beep marks a gap or a nick. Add a layer.

![The strap, wrapped, with both contact faces bare](fig/12-strap-wrapped.png)

### 12.3 Main fuse, strap and B+ ring
*README 15 · 35 min · live: the fuse block's M10 nut and both pack bars from the start; the strap, in-bar and B+ ring as soon as the fuse touches; about 13 V, all against pack minus and against the case*

**Second person:** in the room, knows the emergency page, because this puts 250 A behind the open pack.

**Have ready**
- [P9a] ×1 Main fuse, 250 A, Blue Sea 5189 (Fisheries Supply)
- [J9] ×1 Nut M6 (Bolt Depot)
- [J13] ×1 Disc spring M6 (McMaster)
- Strap (from 12.2), the 5191's own nut (from section 11), Ox-Gard, permanent marker, Kapton

**Tools:** torque wrench (2.3 to 22.6 N·m), deep sockets 13 mm (stud nut) and 10 mm (foot nut), all taped to the mouth. Try each socket on its nut on the bench. <!-- src: hardware-bom.md T9; M6 DIN 934 is 10 AF -->

1. Rings and watch off, glasses on. J1 out: look. J8 out: look.
2. Cover everything except the fuse block and the strap foot with dry cardboard.
3. Peel the Kapton off the fuse seat. Leave the tape on the M10 nut if it can stay.
4. Rub a thin film of Ox-Gard on the foot's landing spot and on the underside of the strap's foot. Wipe off what stands proud. None on the fuse or the 5191 stud.
5. **Is the G10 key standing beside the block? Only then** the fuse onto the 5191 stud, flat. The printed 250 stays readable. The fuse's housing reaches over the key and keeps it from lifting out, but doesn't touch it: look for a gap of about 2 mm between key and housing. **No gap: stop.** The fuse would rest on the key instead of its contact and run hot. <!-- src: bay17.KEY_Z; reviews/2026-12-24-cut-files-g.md MAJOR 1 -->
6. Strap over the stud, on top of the fuse. Its foot drops over the M6 bolt at the contactor's in-bar.
7. Unwrap the B+ ring and lay it on top of the strap. **Its wire is red.** Only three things ever go on this stud: the fuse, the strap and this one thin red ring. A black one here is a fire. <!-- src: pin-check-AH section 1 --> Its wire leaves the way it lies by itself, not across the strap.
8. Blue Sea's nut onto the stud, by hand, two turns.
9. On the foot: disc spring, then nut, by hand, two turns. **Right way round: the hollow side of the disc faces the copper,** the raised centre faces the nut.
10. Look from above: at least 5 mm of air between the block's metal foot and the strap (the model has 7). Look from the side: strap flat on the fuse, foot flat on the bar. If one end stands off, don't pull it down with a nut. Loosen, shift, look again.
11. Top nut: **7.5 N·m**. Hold the ring with a taped finger so that it doesn't turn along. Never above 8.47 N·m, Blue Sea's limit. <!-- src: docs/torque.md Blue Sea studs 7.5, max 8.47 -->
12. Foot nut: **8 N·m**. ⚠️ Our own calculation, no maker value. <!-- src: docs/torque.md strap foot -->
13. Paint a stripe over each nut and onto the copper.
14. Kapton over both nuts, and over any bare copper you can still see on the strap. **The B+ ring's barrel is bare metal:** wrap it all round, two layers, from the nut to 5 mm onto the red insulation, at least 21 mm from the middle of the stud. <!-- src: harness 1786: ring TE 34114 without a sleeve, stiff part 15.8 mm from the hole centre, calculated -->

From here the strap is live, all the way to the contactor.

**Check:**

| Check | Probes | Expect | Reading |
|---|---|---|---|
| Voltage through the fuse | red on the foot nut, black on pack minus | same as the first line of 12.1, within 0.05 V ⚠️ my limit | `reading ____ V` |
| Drop over the fuse and joints | red on the M10 nut, black on the foot nut | 0.00 V | `reading ____ V` |
| Contactor still holds | red on SB175 +, black on SB175 − | under 1 V | `reading ____ V` |
| Thread left on the 5191 stud | look | about 5 mm above the nut <!-- src: README 15 stack: nut top z 292.4, stud end z 297.5 --> | `reading ____ mm` |

**If it's wrong:**
- No voltage at the foot: the fuse is open or not seated. Take the foot nut off first, then the top nut. There is one 250 A fuse and no spare. You dropped the spares because shipping takes about 2 days. <!-- src: hardware-bom.md F1, Chris 2026-12-16 -->
- No thread standing above the nut: something is in the stack twice, or the fuse sits tilted. Take it apart and restack.
- Disc spring fitted upside down: the nut's edge rides on the rim and the outer edge lifts off the copper. Undo, turn it, repeat. 25 discs came in the pack.

**Stop if:** you see a spark bigger than a pinprick when the B+ ring first touches. A tiny one is the board's input charging. More means a load where none should be.

![Stack on the main fuse stud: fuse, strap, B+ ring, nut; disc spring at the foot](fig/12-fuse-strap-stack.png)

### 12.4 J1, then the button, then tape on the inverter's open plug
*README 15-J1 · 20 min · live: strap, in-bar, B+ ring, cell bars, and the fingers of J1 themselves (up to about 13 V between them)*

**Why:** the board gets its cell inputs only now, when its supply is already there. The button is the only way to wake the board.

**Have ready:** the button on its cable C07 (from section 7); the antenna cable, already on the board (from section 11), its jack loose.

**Stop if** a USB cable is in the board, or if the box "pack program" in 11.20 is empty: a bench program can close the contactor on real cells without charging the capacitors first. <!-- src: bringup.md a3f7ae3a -->

1. Peel the Kapton off J1's fingers, without letting them touch metal.
2. **Right way round:** lift the lever of J201. The side marked "THIS SIDE FACES THE BOARD" goes down, the flex lies flat with no twist. Slide it in with two fingers, straight, until it stops, then close the lever.
3. Look along it from the side: level, not tilted, the same depth left and right. Add one to the J1 tally.
4. Cover the inverter's open 6-pin mains plug, CN500, with two layers of Kapton. It is near the front, on the inverter's board, facing up. If the inverter runs, two of its pins carry 120 V AC. The tape stays on until 12.22. <!-- src: README 15-J1: pins 4 and 6 -->
5. Wrap the loose antenna jack in Kapton. Its metal is pack minus.
6. Plug J8. **Don't press the button** while plugging. Lay it on the cardboard, face up, where nothing can press it.

**Check:** nothing happens. No light, no click. The board is still asleep.
**If it's wrong:**
- J1 sits tilted: pull it straight out and plug it once more. Each try costs one of its 20 matings.
- The display lights up: the button was pressed. Hold it 10 s and let go. The board switches off. <!-- src: st_button.h: 10 to 30 s, acts on release -->

![J1 plugged level, and CN500 under Kapton](fig/12-j1-and-cn500.png)

### 12.5 Gate: before the first contactor close
*bring-up 22 and 22a, bench check 16b · 60 min · live: as in 12.4; during and after the self-test also the DC outlet, up to pack voltage*

**Why:** the board checks the cells, the coil and the precharge circuit before it may close the contactor. You check the same things with your own meter. And the precharge now meets the real inverter for the first time: with a blown precharge fuse, or an inverter that draws current, the contactor would close onto empty capacitors.

**Second person:** in the room from line 1 on.

**Have ready:** phone or laptop; the Wi-Fi password and the website password you set when you built the firmware (section 7); a 1 kΩ resistor (from section 7) with two clip leads.

**First, the 40 A label.** Take one yellow "40 A MAX" from the printed sheet (3.1) and tape it across the SB175's mouth, along one edge only, like a flap. Whoever plugs something in has to lift it. <!-- src: ops 24 Dec; docs/power-train.md: 40 A until 13.11 --> No label: no first close. `on ____`

**Then your records from section 7.** No press on the button before this table is full.

| Must be done on the bench | Where | Reading |
|---|---|---|
| Chip's settings written once and read back | 7.26, 7.27 | `done ____` |
| 3.3 V supply in its limits | 7.20 | `____ V` |
| Precharge into the test capacitor | 7.31 | `done ____` |
| Coil's kick seen on a scope, real contactor | 7.32 | `____ V` |
| Charger relay and mains sense | 7.33 | `done ____` |
| Inverter's remote relay switches every time, and the pack image knows that it's fitted | 7.34, 7.39 | `done ____` |
| Current sensor: sign, zero and scale stored | 7.36, 7.38 | `done ____` |
| **Precharge fuse out, then a loose clip: the board refused to close, both times** | 7.39 | `____ / ____` |
| **Bleed numbers:** with the fuse in, about 1.3 V after the first pulse and over 3.0 V within 8 pulses; with it out, 1.5 V or less | 7.39 | `____ V, ____ V` |
| Pack image on the board, released, and its settings read back at the start | 7.39, 7.40 | `____` |
| **Opening time after a crash and after a hang:** every line inside its limit. The longest allowed is 1.1 s | 7.31a, 7.39a | `____ s` |
| **Section 7's last gate passed** | the end of section 7 | `yes ____` |

<!-- src: firmware answers 24 Dec item 4; bringup.md 21a, 21b, and 23: only if 15, 16, 21b, 22 and 22a all passed; bench-checks.md 16, 16a, 16c, 16d. Opening time: firmware agent, 24 Dec -->

⚠️ No firmware prints the bleed numbers yet, and no pack image has been released. **As long as those two boxes are empty, the contactor stays open with the inverter connected.** That's the rule of the bring-up list, not caution on top of it. <!-- src: bringup.md 21b "stop: no step 23" -->

**Why the opening time matters:** if the program crashes, the firmware drops the outputs at once. If it hangs, the contactor and the charger relay stay closed until the watchdog notices, up to about 1 s. ⚠️ Tested on a computer only, until you have measured it in section 7. **As long as that box is empty, don't wake the board with the contactor connected.** Take the strap and J1 out as in 12.10, then pull J4. <!-- src: firmware agent, 24 Dec; 16.1 -->

**Now wake it**

The self-test itself puts pack voltage on the DC outlet, through a 10 Ω resistor, for half a second. The inverter's capacitors keep it there afterwards. <!-- src: selftest.c P3, 500 ms; R911 10 ohm --> Nothing may be plugged into the SB175.

1. Meter on the SB175, clipped on, DC volts. Under 1 V: `____ V`. Hands off the copper.
2. Press the button once, short, and let go. This press only wakes the board. <!-- src: pc_ctl.c: the waking press is ignored until released -->
3. The self-test starts by itself. The front stays black, because the pack doesn't know its charge yet. That's not a failure.
4. On the phone, join the pack's Wi-Fi, `bms-revB`. Open `http://192.168.4.1/`. The page says "testing itself", then "contactor open". Under the charge: "charge not known yet".
5. Read the meter as soon as the page says "contactor open": `____ V`. This is the voltage the precharge reached.
6. **Does the inverter draw current?** Time how long the meter takes to fall by 2 V: `____ s`. Stop after 2 min and write the voltage: `____ V`.
7. **How big are its capacitors?** Film the meter with the phone. Clip the 1 kΩ across the SB175's two contacts. Take the time until the voltage has halved: `____ s`. Resistor off.
8. Millifarads: that time × 1.44. `____ mF` <!-- calc: t = R C ln 2; C[mF] = t[s] / (1 kohm x 0.693) -->
9. Milliamps the inverter draws: millifarads × 2, divided by the seconds from line 6. `____ mA` <!-- calc: I = C dV/dt -->
10. Fill in the table. After 10 min with the contactor open and no page open, the board switches itself off. <!-- src: pc_idle.h open_limit 10 min; an open page counts as use while open -->

| Check | How | Limit | Reading |
|---|---|---|---|
| Pairs 1 to 4 | web page | each 3.00 to 3.60 V <!-- src: pack_core.h PC_CELL_LO_MV 3000, PC_CELL_HI_MV 3600 --> | `____ / ____ / ____ / ____ V` |
| Page against meter, each pair | meter on the two bars of that pair | within 10 mV ⚠️ my limit; the board's own meter is good to 5 mV <!-- src: dashboard text "the meter is only good to 5 mV" --> | `worst ____ mV` |
| Pack voltage | web page and meter, B+ ring to pack minus | over 10.5 V <!-- src: PC_MIN_STACK_MV 10500 -->, both the same within 0.5 V: the chip may be that far off <!-- src: SLUSE13B: stack reading +-0.5 V, bench-checks.md 30 --> | `____ V` |
| Four pairs added up, against the page's voltage | web page, contactor open | within 0.5 V. Over that, one reading is wrong: J1 and the tap screws. Over 0.6 V the board refuses to close <!-- src: bringup-fw.md item 13; firmware 2153 --> | `____ V` |
| Cell temperatures | web page | all near room temperature, not more than 10 °C apart <!-- src: selftest.c B2: over 10 K warns, over 20 K fails --> | `____ °C` |
| Current | web page | 0 A, within 2 A <!-- src: PC_IDLE_MA 2000 --> | `____ A` |
| Self-test | web page: no fault; `http://192.168.4.1/status` for the details | passed, or incomplete with only M1 and M2 not tested: normal without mains <!-- src: section 7.40 --> | `____` |
| **Precharge reaches the pack** | line 5, and step P3 on the status page | within 1 V of the pack, P3 passed <!-- src: selftest.c P3; bench-checks.md 16b --> | `____ V` |
| **Inverter held off** | line 9 | 6 mA or less <!-- src: bench-checks.md 16b --> | `____ mA` |
| **Capacitors on the DC side** | line 8 | 0.6 to 4.7 mF <!-- src: runtime-safety.md section 4 simulated 0.5 to 4.7 mF; bench-checks.md 16a (b): after a 10 ms pulse between 1.0 V and pack - 2 V. calc: 1 - exp(-10 ms / (9.5 ohm x C)) below 1 - 2/13.2 needs C above 0.56 mF; at 4.7 mF 2.5 V --> | `____ mF` |
| Fault number on the front | look at the display | none | `____` |

Lines 6 to 9 are my way of taking two bench checks with a meter instead of a log. ⚠️ Not tried yet.

**Any box outside its limit: stop, and don't close the contactor.** Hold the button 10 s and let go, board off.

**Normal, though it looks alarming:** black front, "charge not known yet", no time left, empty history, "Insulation monitor not calibrated". <!-- src: firmware answers 24 Dec item 3 --> That monitor gets its zero later, in 13.12, and doesn't hold up the first close. Until then the pack has no insulation alarm, and the two shell lines in 12.1 are the only check you have here. <!-- src: bringup.md 25 -->

**If it's wrong:**
- A fault number on the front, above a red E: look it up in 14.9, the fault table.
- "Incomplete" with P checks not tested: the outlet was still over 1 V when the test ran. Hold the 1 kΩ across it for 30 s. The board tries again every 60 s by itself. <!-- src: selftest.c: P checks not tested when LOAD+ is 1.0 V or more, retry 60 s -->
- One pair differs from your meter by more: J1 isn't level, or a tap screw is loose. Board off, then J1 out, and look.
- P3 fails, fault 9, or more than 6 mA: the inverter isn't held off by its remote relay. Don't close. 7.34.
- Under 0.6 or over 4.7 mF: the firmware's check of the precharge fuse isn't proven for that value. Write it down, leave it open, and ask.
- No Wi-Fi: go close, 1 m. The jack has no antenna yet. Still nothing: the board isn't awake, or it runs a bring-up build. Section 7.

### 12.6 First close of the contactor
*bring-up 23 · 15 min · live: from the press on, also the SB175, the 2151 fuse block, the inverter's input and the charger relay's output, about 13 V behind the 250 A fuse*

**Second person:** in the room, because this is the first time the whole power path is live.

**Why unloaded:** a mistake shows itself with the least energy behind it.

**The inverter stays connected,** held off by its remote relay. The firmware needs its capacitors: with nothing at all on the DC side it takes the outlet's quick jump for a blown fuse and refuses with fault 21. That is why the gate in 12.5 comes first. <!-- src: pack_core.c PC_PRE_GATE, E_PRE_OPEN; bench-checks.md line 6; bringup.md 21b, 22a -->

1. Look once more: the "40 A MAX" flap on the SB175 and nothing plugged into it, nothing in the outlet's place, no tool on the pack, cardboard over the cells, CN500 taped.
2. Face away from the copper, glasses on. Press the button short, once, and let go. A press shorter than 1.5 s closes. <!-- src: st_button.h short 30 ms to 1.5 s -->
3. Listen. Expect one firm clack within about a second. No buzz, no crackle.
4. Look at the page: contactor closed, "nothing running", no fault.
5. Meter on the SB175.

| Check | Probes | Limit | Reading |
|---|---|---|---|
| DC outlet | red on SB175 +, black on SB175 − | pack voltage, within 0.3 V <!-- src: PC_LOAD_OVER_MV 300 and PC_TOPUP_GAP_MV 300 as the firmware's own window --> | `reading ____ V` |
| Drop over the contactor | red on the foot nut, black on SB175 + | near 0.00 V; the pack carries under 2 A | `reading ____ V` |
| Current | web page | under 2 A <!-- src: pc_idle.h PC_IDLE_OWN_MAX_MA 2000 --> | `reading ____ A` |

6. Leave it closed for 2 min. Smell. Nothing should smell or get warm, except the contactor's body, a little. The control board and coil use about 10 W. <!-- src: idle draw about 9.7 W, firmware FW-4 -->

**If it's wrong:** press the button. While the contactor is closed, any press opens it at once. <!-- src: pc_ctl.c -->
- It doesn't close and the page gives a reason: the reason is the answer. The list is in 14.9.
- Fault 9 (precharge timed out): something loads the DC side. Look for a load, or an inverter that's switched on.
- Fault 22 (contacts didn't close): **before you press again,** measure the 50 A inverter fuse.

**Stop if:** you hear crackling, see a flash, or smell something. Press the button. If the contactor doesn't open, hands off and go to 14.11. Smoke, sparks or hissing: 14.8.

The design wants the contactor to release within 25 ms. ⚠️ You can't see that here. It was a scope reading on the bench in section 7. <!-- src: bringup.md step 23, step 15 -->

### 12.7 Polarity at the DC outlet, then board off
*README 15-P · 10 min · live: as in 12.6 until you open the contactor; then as in 12.4*

**Why:** a load plugged into a reversed outlet is destroyed at once. A second look costs a minute.

1. Contactor closed. Meter red on the SB175 contact you marked +, black on the other. Expect about **+13 V**. `reading ____ V`
2. Press the button once. One clack. The contactor is open.
3. Meter again, same place. It falls slowly. **"Contactor open" doesn't mean the terminals are dead:** the inverter's capacitors can hold them near pack voltage for minutes. With 4.7 mF and only the board's own bleed resistor it takes about 20 min to get under 1 V. ⚠️ Calculated. Always measure. <!-- calc: 100 k x 4.7 mF = 470 s; ln(13.2/1) = 2.58; 1213 s -->
   To be quicker, hold a 1 kΩ resistor across the two contacts with clip leads: about 15 s. <!-- calc: 4.7 s x 2.58 = 12 s; 14.6 V: 0.21 W, under its 0.25 W -->
4. Hold the button 10 s and let go. The board switches off. The page stops answering.
5. Unplug J8 by its housing. Put the button away.
6. Put the "40 A MAX" flap back over the SB175's mouth.

**Check:** no page, no display, SB175 under 1 V before you go on. `reading ____ V`
**If it's wrong:** reads **−13 V**: open the contactor and swap the marks on the housing, not the bars. Then check that the housing's + and − match the plug you'll use.

**You can stop here for the night.** The strap may stay in: contactor open, board off, cardboard over everything. The lid may rest loosely on top as a cover while it is still bare. With the outlet already in it (12.11), leave it on the bench: wires would hang from it into the pack. Nobody else touches it.

### 12.8 Earth leads: turn them away from the lid
*README 15a · 15 min · live: strap, in-bar, B+ ring, cell bars, J1; under cardboard except where you look*

**Why:** the lid passes close to the earth rings. The model leaves 3.9 mm at the three wall rings, 4.1 mm at the front-plate ring, and 1.6 mm under the lid's top for the lid's own leads. A ring that turned while its nut was tightened uses that up. <!-- src: README 15a -->

1. Look at each earth ring near the top edge: three on the walls, one on the front stud.
2. Each lead must leave its ring pointing **inward and down**.
3. Turn back any ring that points up or outward. If a ring won't turn by hand, bend the lead, over something round of at least 9 mm. Never bend at the ring's sleeve.
4. Tie any lead that springs back outward. One cable tie, head pointing inward.

**Check:** lay a straight ruler across the top edges of the case above each ring. No ring or lead touches it.
**If it's wrong:** don't loosen an earth screw to turn a ring. The wall screws can't take a torque tool any more. Bend the lead.

### 12.9 Earth test of the case, first time
*README 16 · 40 min · live: strap, in-bar, B+ ring, cell bars, J1; all covered. The test current runs only in the case*

**Why:** if a mains wire ever touches the case, this path must carry the current that trips the breaker. The case is powder-coated, so every joint depends on a scraped or screwed contact that you can't see.

**Tools:** bench supply, 5 A with current limit; two leads that carry 5 A for a minute, with clips; multimeter; timer; one M3 × 6 lid screw from the bag as a probe point.

1. Supply away from the pack: set 3 V and 5 A with its leads clipped together. Then output off.
2. Clip minus to the front stud's nut. Clip it to the nut, not to a ring.
3. Run the M3 screw by hand into one lid-screw thread at the top edge of body half B. Clip plus to that screw.
4. Meter on millivolts or 2 V DC. Black probe **on the front stud itself**, red probe **on the head of the M3 screw**. Not on the clips: the clips' own resistance would count.
5. Output on. Read the voltage after 5 s and after 60 s at 5 A, and tug the lead gently: no jump, and no rise of more than a tenth. Output off.
6. Resistance is that voltage divided by 5 A. **0.50 V means 0.1 Ω, the limit.** <!-- src: README 16: 5 A, 60 s, 0.1 ohm; in-house limit -->
7. Repeat with the screw in body half A.
8. The two plates have no bare spot to clip to. Never scrape the coat for one. The rear plate sits in the path to body A, so the body A reading proves it. ⚠️ The front plate is proven only by its stud, which is pressed into it. <!-- src: README 16 and "Protective earth": chain front stud, body B, rear plate, body A -->

| Path | Volts at 5 A after 60 s | Ohms | Limit |
|---|---|---|---|
| Front stud to body B | `____ V` | `____ Ω` | 0.1 Ω (0.50 V) |
| Front stud to body A, through the rear plate | `____ V` | `____ Ω` | 0.1 Ω (0.50 V) |

Compare with 9.13 and 9.23: `____`. A joint that got worse since then is moving. The last test before mains is 12.19.

**If it's wrong:**
- The supply doesn't reach 5 A at 3 V: too much resistance somewhere. Clean and move the clips first.
- Body B fails: the joint between the front stud and body B's wall. It can be seen from above but not tightened to a value in the filled pack. The pack comes apart, back to section 9.
- Body A fails and B passes: the rear plate or one of its jumpers. The same way back.
- A finger-warm joint during the 60 s points at the bad one.

0.1 Ω is our own limit, not a maker's or a standard's for this pack. ⚠️

### 12.10 Isolate the pack and set up the lid
*README 17 · 40 min · live at the end: both pack bars, the main fuse block's stud and the B+ ring's landing place. The strap and everything behind it is dead*

**Why:** the next steps bring a metal lid, loose nuts and four bare earth rings beside the open pack.

1. Contactor open, board off, J8 out: look at all three.
2. Kapton off the strap's two nuts. Foot nut off first, then the top nut. One at a time, taped socket.
3. Lift the B+ ring off. Wrap it in Kapton at once, the bare barrel too, and tuck it away from metal.
4. Lift the strap out, foot end first. Leave the fuse on its stud. Its top is live.
5. Kapton over the fuse and the stud. Two layers.
6. J1: lift the lever, then pull the flex straight out. Kapton over its fingers. Lay it beside the board.
7. Lay a dry sheet of cardboard over the whole open top. Tape its edges to the case. On the converter side it goes round C15's three wires, which come up over the wall there.
8. Lift the inlet that hangs outside the converter-side wall and hold it out of the way. Stand a steady box or stack of books there, beside the long wall, to the height of the pack's own lid: **about 370 mm** above the bench. It must not wobble. <!-- src: README 17 (b) -->
9. Lay the inlet on the box. Its pins and both earth rings stay taped.
10. Put two strips, 10 mm thick, on the box, so that the outlet's cover can hang free under the lid. <!-- src: README 17 (b) -->
11. **Not the bench, and not a higher box.** On a 420 mm box the mains lead has only about 17 mm to spare. ⚠️ Calculated from the model, never tried. <!-- src: README 17 (b); docs/harnesses.md -->

**Check:** red on the strap foot bolt, black on pack minus: 0 V. `reading ____ V`
**If it's wrong:** the foot still shows voltage: something bridges the fuse to the in-bar. Don't go on.

![The lid upside down on its support beside the converter-side wall, cardboard on the pack](fig/12-lid-support.png)

### 12.11 Outlet into the lid, on the bench
*README 17 (a) · 20 min · live: nothing. On a bench away from the pack*

**Why on the bench:** the outlet snaps in with force, and here it can't be done over the pack. It comes with its wires on, so they go through the opening first. You can do 12.11 and 12.12 days earlier, as soon as 6.27 is done.

**Have ready**
- [X3] ×1 Lid, red, with one M4 stud (SendCutSend)
- [P13b] ×1 Mains outlet, Qualtek 738W-X2/35 (DigiKey), wired in 6.27
- [V16] ×1 Cable C16, inverter mains output, soldered to the outlet (from 6.27)

1. Stand the lid on two blocks, its red outside up, with the outlet opening free between them. The stud and its thread point down and touch nothing.
2. Find the square opening, 24.5 mm. The outlet's face goes on the **outside** (red, top) face, its lugs inside.
3. From **outside**, feed C16's 6-way plug through the opening, then the ring of PE OUTLET, then the wires. Don't pull on the lugs. The plug is 23.7 × 10.5 mm and passes with little room. <!-- src: README 17 (a) -->
4. **Right way round:** the G lug, the one with the round earth slot on the face, points as in the picture. Check that PE OUTLET reaches the lid stud without a pull.
5. Press straight down with both thumbs, on the frame, until both latches click. No wire may lie between frame and lid.

**Check:** pull from inside with a finger on the body. It doesn't move. Look from inside: both latches stand out over the edge. Seen on the outlet's face, the **narrow** slot is the one with the black wire, the wide slot has the white one, the round one has two green/yellow.
**If it's wrong:** it won't latch. The coated lid is 1.70 to 1.97 mm thick and the outlet takes 2.0 mm at most. Scrape the coat only where the two latches sit, inside face, and press again. <!-- src: README 17 (a) --> The plug won't pass: file the coat off the opening's edge, don't cut the wires. There is one outlet and one C16 in the orders.

![Outlet from inside: L, N and G lugs, latches](fig/12-outlet-inside.png)

### 12.12 Button and the inlet's screws, on the bench
*README 17 (a) · 15 min · live: nothing. On the bench, as in 12.11*

**Why now:** both go through the lid from outside. Later the lid lies on that face.

**Have ready**
- [V07] ×1 wake button on cable C07 (from section 7)
- [C5] ×1 Cable tie 100 mm (DigiKey)
- [S10] ×2 Button head M3 × 10 (Bolt Depot)

**Tools:** pliers, tape, multimeter

1. Take the nut off the button.
2. Push the cable's plug through the Ø19 hole in the lid from **outside**, then through the nut. You tried this in 8.14.
3. Push the button into the hole. Nut on from inside, by hand, then a quarter turn with pliers over tape. ⚠️ No torque from the maker in our files.
4. **Gather the spare lead.** Measure 160 mm back from the plug and leave that free. Fold the rest, about 140 mm, into a flat bundle of three close behind the button. One cable tie, snug, not biting into the wires. The free 160 mm still reaches the board with the lid held 100 mm up, and a longer loop could swing into the fan. <!-- src: C07 300 to 310 mm: sheet C07; J8 to button with the lid 100 mm up: 95 mm, from out_tower17 STLs, 24 Dec; open space under the button x -145 to -105, y -65 to -5 -->
5. Put the inlet's two M3 × 10 screws through their holes from outside. Hold both heads with tape: they get their nuts in 12.13. <!-- src: README 17 (a) -->
6. Tape the button's cable and C16 inside the lid, so that nothing swings when you carry it.

**Check:** the button doesn't turn when you twist it. It clicks and springs back. Meter on J8's two pins: open, and closed while you press.
**If it's wrong:** open all the time: a solder lug of the button. Section 6, C07.

### 12.13 Lid onto its box, then the inlet into the lid
*README 17 (b) and (c) · 25 min · live: pack plus at the main fuse block, under the cardboard. The mains lead's other end is in the charger, which isn't connected to a wall*

**Second person:** in the room from here to the end of 12.14, because a metal lid and loose nuts move beside the live main fuse block. They help to turn the lid.

**Have ready**
- the lid from 12.12
- [P13a] ×1 Mains inlet, Schurter 6100-3, 3-144-633 (Newark), already on C15 and hanging outside the wall (from 6.28)
- [S11] ×2 Split washer M3 (Bolt Depot)
- [S12] ×2 Nut M3 (Bolt Depot)

**Tools:** small torque driver (0.1 to 1.2 N·m) with the 2 mm hex bit, 5.5 mm spanner, ruler.

1. Cardboard on and taped? Strap out? Look.
2. The second person holds the inlet up, off the box. Turn the lid over **beside** the pack, never above it. It lies upside down on the box, the way an opened book cover does: its front end still at the front, and the long edge that belongs on the converter-side wall next to that wall, about **5 mm** off it. <!-- src: README 17 (b) -->
3. The end plates stand about 8 mm out past the wall, and the lid is only about 1 mm shorter than the gap between them. If a corner catches, move the lid out to about 10 mm from the wall. The leads have that much to spare ⚠️. <!-- src: STL: plates y ±95, walls y ±87, lid x -165.2 to 175.0, plate faces -165.8 and 175.5 -->
4. Look underneath: the outlet's cover hangs free between the strips, and no wire lies under the lid.
5. Take the tape off the wires on the outside of the wall; the Kapton on the wall's edge stays. Take the tape off the inlet and hold both earth rings aside. Bring the inlet over the wall's top edge and over the lid's turned-up edge into the lid.
6. It goes into its opening from the **inside**. Its three pins look out through the lid's face. The flange lies against the inside of the lid.
7. **Right way round:** the earth pin is the one alone in the middle row. The lead PE INLET must be able to reach the lid stud.
8. On each screw: split washer, then nut. Tighten each to **0.4 N·m**. With a 5.5 mm socket on the driver, turn the nuts and leave the heads taped. Without one, the second person lifts the lid's front edge a little, you turn the heads and hold the nuts with the spanner. Then take the tape off. <!-- src: README 17 (c) -->
9. Now look at the slack: the mains lead should have about 65 mm to spare, the chassis lead far more. ⚠️ Straight-line figures from the model, never tried. <!-- src: README 17 (b) -->

**Check:** the inlet doesn't move in the lid. Black on L, white on N, no bare metal on either. No lead is taut, and none is pinched between lid and wall.
**If it's wrong:** the mains lead pulls: move the box closer, or lower it. Never stretch the lead: its other end is in the charger and can't be reached.

### 12.14 Four earth rings on the lid stud
*README 17 (d) · 25 min · live: as in 12.13*

**Second person:** in the room, as in 12.13.

**Why:** the inlet, the outlet, the charger and the lid itself all get their earth through this one nut. ⚠️ The stack of four rings comes from the model and from the dry trial in 6.3. It hasn't been tested with current before 12.17.

**Have ready**
- the four leads with their rings: PE OUTLET, PE INLET, PE CHARGER, and PE CHASSIS LEAD from the front plate
- the paper card from 6.3
- [S19] ×1 Conical spring washer M4 (McMaster)
- [S2] ×1 Thin nut M4, zinc-plated steel (McMaster)

**Tools:** large torque driver (1 to 6 N·m) with the 1/4 inch adaptor and 7 mm **deep** socket, plastic stick or pliers with taped jaws, calipers, multimeter, permanent marker.

1. Free the chassis lead from the front plate and bring its loose end over into the lid. Take the Kapton off all four rings.
2. Lay the card beside the stud, FRONT toward the lid's front edge.
3. Rings onto the stud **in this order**, each flat on the one below. Directions are for looking into the lid with its front edge at 12 o'clock:

| Order | Lead | From | Sleeve points to |
|---|---|---|---|
| 1, on the lid | PE OUTLET | outlet's G lug | just before 8 o'clock |
| 2 | PE INLET | inlet's earth lug | just after 2 o'clock |
| 3 | PE CHARGER | C15 | between 9 and 10 o'clock |
| 4, on top | PE CHASSIS LEAD | front stud | 4 o'clock |

<!-- src: README 17 (d): outlet 238, inlet 69, charger 291, chassis 121 degrees from +x toward +y, ±5; seen from inside the lid the angle runs clockwise from the front: 7:56, 2:18, 9:42, 4:02 -->

4. Conical washer: **hollow side toward the rings.** Then the thin nut, by hand.
5. Line the four sleeves up with the card, within 5°. No two sleeves touch.
6. **1.6 N·m.** Hold the sleeves with the stick while the nut runs down, so none turns with it. Paint a stripe across nut and stud. Write down the date and time: `____`. The 24 h wait of 12.19 starts here. <!-- src: README 17 (d) -->
7. Measure the thread past the nut: **2.5 mm or more.** `reading ____ mm` ⚠️ Calculated worst case: 2.48 mm. <!-- src: README 17 (d); docs/hardware-bom.md S18 -->
8. Pull lightly on each lead at its sleeve: no ring turns.

**Check:** continuity from the lid stud to the inlet's earth pin, to the outlet's G lug and to the front stud: all three beep. The charger's earth is measured in 12.17.
**If it's wrong:** the washer is upside down when its raised centre touches the rings. A sleeve turned and touches its neighbour: undo the nut with a plain spanner, set the rings again and use a new conical washer. A ring slides on its wire: that crimp is bad. Outlet and chassis leads: new ring at the bench, lid off again. Inlet or charger lead: as in 12.16, last lines.
**Stop if:** the stud turns in the lid, or clearly less than 2.5 mm of thread stands past the nut.

### 12.15 Lay the lid's leads in their places
*README 17 (e) · 15 min · live: as in 12.13*

**Why:** the model leaves 1.6 mm under the lid's top for these leads. A lead that stands up meets the inverter when the lid closes. <!-- src: README 15a -->

**Tools:** a round rod of 18 mm or more as a bending form

1. Take off the tape that held C16 and the button's cable. PE INLET runs along the outlet's front side and round its converter-side corner to the stud. <!-- src: README 17 (e) -->
2. PE OUTLET and PE CHARGER run under the inlet's rear edge.
3. The chassis lead leaves toward the converter-side edge and over to the front stud. It has a lot of slack here. That is right.
4. Every bend goes over the rod, 9 mm radius or more, never at the mouth of a sleeve.
5. Press the leads down toward the lid's plate. None may stand up by more than its ring's sleeve.

**Check:** no lead lies across the button's hole, the antenna's hole or the outlet's latches. The four sleeves still don't touch. No earth ring or lead touches the L or N lugs.
**If it's wrong:** a lead springs back: bend it again over the rod. Don't turn a ring under its nut.

### 12.16 Mains test 1: is the right wire on the right pin?
*README 17 (g) · 25 min · live: nothing at the lid. The pack is under cardboard, strap out*

**Why now:** the three mains tests all happen before any mains comes near the pack. After the lid is on, a swapped wire can't be seen.

**Have ready**
- [P15] ×1 Wall cord, 2 m (DigiKey)

**Tools:** multimeter with thin probes.

**The trap:** the outlet has safety shutters. One probe pushed into one slot reads "open" on a perfectly good outlet. So the wall cord's plug opens the shutters for you, and you measure at the cord's other end.

1. Check the cord by itself first, on the bench: each of the three wires end to end, and none to another. Write its earth wire's resistance: `____ Ω`. Set the meter to zero first by touching the probes. For 2 m expect about 0.04 Ω, the same as in 8.12.
2. Push the cord's plug into the pack's outlet, in the lid.
3. C16's 6-way plug is still loose. Its wires: black on pin 6, white on pin 4, green/yellow on pin 1. Pins 2, 3 and 5 are empty. <!-- src: C16 sheet: 6 L, 4 N, 1 FG -->
4. Work down the table.

| From | To | Expect | Reading |
|---|---|---|---|
| Cord's L hole | C16 pin 6, black | beep | `____ Ω` |
| Cord's N hole | C16 pin 4, white | beep | `____ Ω` |
| Cord's earth hole | C16 pin 1, green/yellow | beep | `____ Ω` |
| Cord's L | cord's N | no beep, open | `____` |
| Cord's L | earth | open | `____` |
| Cord's N | earth | open | `____` |
| Inlet's L pin | inlet's earth pin | open | `____` |
| Inlet's N pin | inlet's earth pin | open | `____` |
| Inlet's earth pin | lid stud | beep | `____ Ω` |
| Inlet joints by eye | black on L, white on N, green/yellow on earth | yes | `____` |

L and N at the **inlet** may show some resistance to each other: the charger is connected to them. That's normal. Write it down: `____ Ω`. A dead short, under 1 Ω, isn't.

**If it's wrong:** measure again first. Both cables passed this test at the bench (6.27, 6.28). If a joint is really wrong, no iron comes near the open pack while the lid lies there:
- **Outlet side:** nut off the lid stud, the inlet's two nuts off, inlet out of the lid and hung back over the wall. Carry the lid with outlet and C16 to the bench and repair it as in 6.27.
- **Inlet side:** C15 can't leave the charger. The pack stays as in 12.10: strap out, J1 out, cardboard taped down. Lid off as above, then lay the inlet on the far side of the box and repair it there as in 6.26. Second person in the room, iron and wire ends always on the side away from the pack. <!-- own procedure: the README has no repair path; precautions as in the plan before 24 Dec -->
- Then do 12.13 to 12.18 again, every reading.

### 12.17 Mains test 2: earth, 5 A through every path
*README 17 (h) · 60 min · live: nothing in the test path; the pack's plus is live under the cardboard*

**Tools:** as in 12.9.

Same method as 12.9: supply clips on the outside, meter probes on the metal itself, 60 s at 5 A, volts divided by 5. The gentle tug and the two readings of 12.9 count here too. Supply minus on the **lid stud** for the lines from the lid stud, on the front stud for the others.

1. The outlet's earth is measured through the cord, because of the shutters. Take off the cord's own earth resistance from 12.16.
2. The charger's case: probe on a bare screw head on the charger, not on paint.

| Path | Volts at 5 A after 60 s | Ohms | Limit |
|---|---|---|---|
| Lid stud to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Inlet's earth pin to lid stud | `____ V` | `____ Ω` | 0.1 Ω |
| Outlet's earth to lid stud, through the cord | `____ V` | `____ Ω`, minus cord: `____ Ω` | 0.1 Ω after subtracting |
| Body B to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Body A to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Front plate (its stud's nut) and rear plate (through the body A line) | see above | | 0.1 Ω |
| Charger's case to front stud | `____ V` | `____ Ω` | 0.1 Ω |

<!-- src: README 17 (h): list and 0.1 ohm, 5 A, 60 s -->

The inverter's case isn't in this list. Its earth arrives with C16's plug, so it is measured in 12.22.

**If it's wrong:**
- Lid stud to front stud fails: one of the chassis lead's two crimps, or the nut on the lid stud. Both are reachable now. The front stud's nut takes no torque tool with the plate on: if that one is loose, the front plate comes off.
- Inlet's earth pin fails alone: the crimp or the solder joint of PE INLET. Outlet's earth fails alone: the same on PE OUTLET. Repair as in 12.16, last lines.
- All of them fail together: the nut on the lid stud, or a ring that doesn't lie flat. Undo, look, new conical washer, 1.6 N·m, and the 24 h start again.
- Charger's case fails alone: its earth runs only through the mains lead. Check the crimp of PE CHARGER first. If it is good, the fault is at the plug in the charger, and deck 2 has to come out.

### 12.18 Mains test 3: nothing touches that shouldn't
*README 17 (i) · 30 min · live: the pack's plus under the cardboard; nothing in the test path*

**Why:** 12.16 found a wrong wire. This one finds a mains wire that touches the case or the pack's copper. A wire that only nearly touches still gets through, and that is why the wall side runs from a GFCI outlet for good: 3.6. <!-- no 500 V test: Chris 29 Dec, MB-56 -->

**Tools:** multimeter with a range of 20 MΩ or more, clip lead, isopropyl alcohol.

1. C16's 6-way plug hangs free, touching nothing. Strap out: look.
2. **Look at every mains joint in the lid** in good light: sleeve over the whole joint, no strand, no burnt or cut insulation, no flux left. Wipe with alcohol and let it dry.
3. **Outlet side:** cord still in the outlet. At the cord's end, join L and N with a clip lead. The meter check of 3.6 between that pair and the cord's earth, both ways round. Move the leads gently while you read.
4. Same pair against pack minus, then against the strap's foot bolt: DC volts first, about 0 V. Then ohms: open. If the volts aren't about 0, don't switch to ohms: a mains wire touches the pack.
5. **Inlet side:** join the inlet's L and N pins with the clip lead. The same against the inlet's earth pin, both ways round.
6. Same pair against pack minus and the strap's foot bolt, volts first, then ohms, as in line 4.
7. Take the clip leads off.
8. **Take the cord out of the outlet and put it in another room.** Its other end fits the pack's own inlet. A cord from the pack's outlet to the pack's inlet must never happen.

| Side | Against | Limit | Reading |
|---|---|---|---|
| Outlet, L with N | earth | open both ways | `____ / ____` |
| Outlet, L with N | pack minus, foot bolt | about 0 V, then open | `____ / ____` |
| Inlet with the charger, L with N | earth | open both ways; may climb for a few seconds | `____ / ____` |
| Inlet with the charger, L with N | pack minus, foot bolt | about 0 V, then open | `____ / ____` |

**If it's wrong:** any number that stays: stop. Damp flux is the usual cause. Clean the joints with alcohol, dry them for an hour, test again. Still a number: open the boots and look for a strand. Any soldering goes as in 12.16, last lines.
**Stop if:** a reading still isn't open. No wall cord until it is.

**You can stop here.** The strap is out, J1 is out, and everything behind the fuse is dead. Cardboard on, lid left on its box beside the pack. Don't lay it over the pack now: its leads would be bent under it.

### 12.19 24 hours later: earth test again, then two thermocouples
*README 16 repeat, and 19 and 20 · 70 min, after a wait of 24 h from 12.14 · live: pack bars and the main fuse's top, covered*

**Why wait:** the case's own joints are days old by now, but the four rings on the lid stud are new. The earth rings press on coated metal. The coat creeps, and a joint that was good on the first day can go loose. It shows as resistance. **What requires the 24 h:** our own rule, not a maker's text. <!-- src: README 16 --> The nuts aren't tightened again. In the filled pack no torque tool reaches the wall and rear screws.

**Tools:** as in 12.9; thermometer with two wire probes, insulated tips (in no order yet); Kapton.

**Test**
1. Repeat every line that has a joint in it, with the same method.

| Path | First time | After 24 h | Limit |
|---|---|---|---|
| Front stud to body B | `____ Ω` | `____ Ω` | 0.1 Ω |
| Front stud to body A, through the rear plate | `____ Ω` | `____ Ω` | 0.1 Ω |
| Lid stud to front stud | `____ Ω` | `____ Ω` | 0.1 Ω |
| Inlet's earth pin to lid stud | `____ Ω` | `____ Ω` | 0.1 Ω |
| Outlet's earth to lid stud: this time from the G lug, inside the lid. The cord stays in the other room | `____ Ω` | `____ Ω` | 0.1 Ω |
| Charger's case to front stud | `____ Ω` | `____ Ω` | 0.1 Ω |

A reading inside the limit that has doubled since the first time is a joint that is moving. ⚠️ My rule: wait another 24 h and measure a third time.

**Thermocouples, while nothing here is live**

2. **Probe 1, for the first charge:** find the charger relay on deck 2 and its pin 30, the push-on with the wire from the charger. Tape the probe's tip flat on the push-on's **insulation**. Three layers of Kapton. That metal is at pack plus while charging, so the tip must be an insulated one.
3. **Probe 2, for the load test:** tape the second tip to the top of the inverter's case, over its DC end, the end with the Powerpoles.
4. Lead both wires out through a hole in the front grill, away from the mains lead and the fan. Label them 1 and 2 outside.

**Check:** both read room temperature, and a warm finger on the tip shows.
**If it's wrong:** a probe that can't reach: leave probe 2 out and fit it when you open the lid for the load test. Probe 1 isn't optional.

### 12.20 Clean and count before the strap goes back
*README 17 (j) · 20 min · live: pack bars and the main fuse's top as soon as the cardboard is off*

**Why:** one clipped strand on the cell bars is a short that waits for a knock.

1. Lift the cardboard flat, like a tray, so that nothing slides off it into the pack.
2. Look with a torch along both bays, the board and the fuse blocks: wire ends, tape, nuts, screws, washers.
3. Pick up what you find with plastic tweezers or tape, not a magnet and not metal tweezers.
4. Count your tools and the loose hardware from this section.

**Check:** nothing found on a second look from the other side.
**If it's wrong:** something fell where you can't see it: don't fit the strap. Find it first, even if a deck has to come up.

### 12.21 Strap back, then J1
*README 17 (j) · 35 min · live: strap, in-bar and B+ ring from the first touch*

**Have ready:** strap, nuts and disc from 12.10.

1. **J1 is out, J8 is out:** look at both.
2. Repeat 12.3 from line 4: Ox-Gard film renewed, strap on the fuse, B+ ring on the strap, both nuts by hand, then **7.5 N·m** on top and **8 N·m** on the foot. New stripes, new Kapton.
3. Only then J1: Kapton off its fingers, straight in, level. One more on the tally.
4. One cable tie, [C5] ×1: the long chassis lead to the mains lead.

**Check:** red on the foot nut, black on pack minus: pack voltage. `reading ____ V`. SB175: under 1 V. `reading ____ V`
**If it's wrong:** as in 12.3 and 12.4.

Write down the date and time: `____`. The second tightening in section 13 is due no earlier than 24 h after this.

### 12.22 Inverter's mains plug, and the inverter's case
*README 17 (j) · 20 min · live: strap, in-bar, B+ ring, J1. No mains: the contactor is open*

1. Contactor open and board off: look. SB175 under 1 V.
2. Kapton off the inverter's plug strip CN500. Look that no scrap is left on a pin.
3. Plug C16 in. **Right way round:** it goes one way only, latch to latch. Black must be on pin 6 at the inverter's marking.
4. Bench supply again, 5 A for 60 s: from the inverter's case, on a bare screw head, to the front stud. **At most 0.1 Ω.** `____ V`, `____ Ω`. Its earth arrived with this plug, so nothing has tested it before.
5. Coil the spare mains lead beside the inlet, in one flat loop, away from the fan and from every edge.

**Check:** tug C16's plug: latched. Reading in the limit.
**If it's wrong:** the case reads open: pin 1 isn't seated, or the G lug's second wire let go. Unplug C16 and check pin 1 to the lid stud.

### 12.23 Antenna jack through the lid
*README 17 (k) · 40 min · live: as in 12.22. The bare jack is pack minus*

**Why the fuss:** the jack's metal is joined to pack minus on the board. The lid is earth. They must not touch, or the insulation of the whole pack from its case is gone.

**Have ready**
- [P16c] ×2 Nylon shoulder washer, Keystone 7687 (DigiKey; 4 bought)
- Antenna cable, already on the board (from section 11)
- Antenna, for a trial fit
- Glue-lined heat-shrink 3/8 inch, one piece about 20 mm. ⚠️ Try it over the jack's hex first
- Loctite 243

**Tools:** two 8 mm spanners, multimeter.

1. Trial on the bench of your hand, before the glue: jack, both washers, lid's thickness, nut. Screw the antenna on. It must seat fully on the thread left past the nut, about 5.5 mm. <!-- src: README 17 (k) --> If it doesn't, one flat nylon washer of 0.25 mm goes inside. ⚠️ That washer is in no order.
2. Dry cardboard back over the copper.
3. Tip the lid up on its long edge on the box, beside the converter-side wall, so that you can reach both faces. Lying flat there, the antenna cable has about 60 mm to spare; tipped up it has less. ⚠️ Straight-line figure from the model. Bring the jack to its hole first and see how far you can tip. **The cable never carries the lid and never pulls on the board.** Your second person holds the lid. <!-- src: README 17 (b) and (k) -->
4. Heat-shrink over the jack's hex and the first 15 mm of its cable. The flange's face, which meets the washer, stays bare.
5. The hole is the small one, 8.3 mm. Leave the coat round it.
6. One nylon washer from inside, shoulder into the hole. One from outside, shoulder into the hole.
7. Push the jack out through both from inside.
8. One small drop of Loctite on the thread, none on the nylon. No metal washer.
9. Nut outside. Hold the inner hex with one spanner, turn the nut with the other: **0.8 to 1.1 N·m**, which is two fingers on a short spanner, no more. ⚠️ The orders have no torque tool that takes an 8 mm nut. <!-- src: README 17 (k): 7 to 10 in-lb -->

**Check:** ohmmeter, jack's outer thread to the lid stud: **open.** `reading ____` Only the two nylon washers keep them apart, less than 1 mm of it, and the jack is joined to the pack's minus side. <!-- src: docs/reviews/worst-gaps-2026-12-24.md finding 2 -->
**If it's wrong:** it beeps: a shoulder isn't in the hole or is cut. Nut off, new washers. You have two spares. Loctite 243 on a nut that you undo at once is no problem. Wipe it and use a new drop.

**Stop if:** the reading isn't open. The lid doesn't go on like that.

![Antenna jack: two nylon washers, shoulders into the hole, nut outside](fig/12-antenna-jack.png)

### 12.24 Gate: before mains
*own gate, README 17 (g) to (k) · 20 min · live: as in 12.22*

**Why here:** the lid is still open. In half an hour every one of these is hidden, and the next plug that goes in is a wall plug.

| Check | How | Limit | Reading |
|---|---|---|---|
| Right wire, right pin | 12.16 | every line as expected | `____` |
| Earth of lid, inlet, outlet, walls, charger | worst line of 12.17 | 0.1 Ω | `____ Ω` |
| Earth after 24 h | worst line of 12.19 | 0.1 Ω | `____ Ω` |
| Earth of the inverter's case | 12.22 | 0.1 Ω | `____ Ω` |
| L and N to earth, outlet side | 12.18 | open, both ways | `____` |
| L and N to earth, inlet side | 12.18 | open, both ways | `____` |
| L and N to the pack's copper, both sides | 12.18 | about 0 V, then open | `____` |
| Antenna jack to lid | 12.23 | open | `____` |
| Sleeves on all four mains joints | look | no bare metal | `____` |
| Charger's switch and setting | written on the record sheet in section 8 | on, taped; 2-stage; 14.2 V, within 0.05 V <!-- src: README 0a --> | `____ V` |
| Inverter's earth and neutral test | record sheet, section 8 | both legs near 60 V to earth, or a GFCI adaptor is on the outlet | `____ V, ____ V` |
| **Opening time after a crash** | record sheet, 7.31a and 7.39a | every line inside its limit, 1.1 s at most <!-- src: firmware agent, 24 Dec; runtime-safety.md section 11 --> | `____ s` |
| Wall cord | look | in another room | `____` |
| Fire things | look | smoke alarm, clear way out, phone | `____` |

**Any box outside its limit: stop, and leave the lid open.** No opening time, no wall cord: the charger relay hangs on the same program. Take C16 out of the inverter, then strap out as in 12.10, before you repair a mains joint as in 12.16.

### 12.25 Button plug, antenna cable coil, lid down
*README 17 (j) · 40 min · live: strap, in-bar, B+ ring, J1 under the lid you're holding*

**Second person:** holds the lid level, because you need both hands for the plug and the coil.

**Have ready**
- [S4] ×6 Button head M3 × 6 (Bolt Depot)
- [S5] ×6 Flat washer M3 (Bolt Depot)
- [C5] ×1 Cable tie 100 mm (DigiKey)

**Tools:** small torque driver, 2 mm hex bit.

1. Lift the cardboard out flat. Take the Kapton off the converter-side wall's top edge as the mains lead comes away from it.
2. Turn the lid over beside the pack, not above it. Second person holds it level about 100 mm above the pack, right way up. No higher: the button's lead has 160 mm free and the antenna cable is short.
3. Plug J8. **Don't touch the button's face.** This one may be plugged with the strap in, contactor open.
4. Coil the spare antenna cable into 3 turns of 18 mm across, a thumb's width, hanging straight under the jack. One cable tie. <!-- src: README 17 (k) -->
5. Lead the mains lead (C15) back inside the wall, up by the front corner, in front of deck 2. **At least 6 mm from the Z-strap**: this is the look that 11.23 left open. The model gives 6.4 mm with the lid on. <!-- src: versions/v17-option-d/clearance.txt -->
6. Lower the lid. Watch five things: the button's lead bowing toward the strip side and not into the fan, the mains loop beside the inlet, the earth leads bending over and not at a sleeve, the coil hanging free, the thermocouple wires out through the grill.
7. It must sit down by its own weight. If it stands up anywhere, lift it and look. Don't press.
8. Start all six screws with a washer under each head, two turns each.
9. Centre the lid by eye: the same gap all round.
10. **0.4 N·m** each, corner to corner. The threads tear out at 0.9 N·m. <!-- src: README 17 (j) and torque.md lid screws -->

**Check:** all six tight, gap even, nothing rattles when you tap the lid. Ohmmeter: head of a lid screw to the inlet's earth pin beeps.
**If it's wrong:** a screw turns without getting tight: the clinch nut is torn. Leave that screw out and write it down. Two spare screws came in the bag; a new nut needs the case empty.

### 12.26 Antenna
*README 18 · 5 min · live: nothing outside*

**Have ready**
- [P16a] ×1 Wi-Fi antenna, Abracon PRO-EX-348 (DigiKey)

1. Hold the jack's nut with an 8 mm spanner, so that the jack can't turn and twist its cable inside.
2. Screw the antenna on by hand, snug: 0.8 to 1.1 N·m. It stands 28 mm up. <!-- src: README 18 -->

**Check:** antenna metal to the lid (a lid screw's head): **open.** `reading ____`
**If it's wrong:** it beeps: go back to 12.23. The lid comes off as in 14.1.

### 12.27 Labels, and leave it
*README 15-P · 10 min · live: nothing outside*

1. The labels come from the printed sheet, with clear tape over the paper.
2. Fresh yellow "40 A MAX": on the lid at the SB175's opening, taped along one edge so it hangs over the mouth. The old flap goes in the bin. It stays until 13.11 has passed. `on ____`
3. Beside the SB175: "12 V LiFePO4, 14.6 V max. Never connect another battery here."
4. Beside the inlet: "Charger only. Wall power in: GFCI outlet only. Never from this pack's own outlet."
5. Write the J1 tally and the date on the record sheet.

**Check:** meter on the SB175: under 1 V. `reading ____ V`. The page doesn't answer: the board is off.

The pack is closed, dark and off. It can stay like this. It draws about 6 µA. <!-- src: off current about 5.6 uA typ, firmware FW-4 --> The wall cord goes in for the first time in section 13.
