## 12. Closing: fuse, first close, earth test, lid

At the end of this section the pack is shut, its mains wiring is tested, and nothing has been plugged into a wall yet. Before you start, sections 5 to 11 must be finished: module in the case, decks and power bay in, every lead and J2 to J7 plugged, and the board through its bench tests (section 7). Hands-on it is about 13 h, so two or three evenings, plus one wait of 24 h. You can stop safely in two places: after 12.7 (board off, strap may stay in), and after 12.18 (strap out, which is where the 24 h wait falls).

<!-- src: whole section: versions/v17-option-d/README.md steps 15, 15-J1, 15-P, 15a, 16, 17 (a) to (k), 18; bringup.md steps 22 and 23. Times are the writer's estimates -->

**Words used here**
- **Strap:** the copper Z-strap from the main fuse to the contactor. It is the pack's service disconnect.
- **B+ ring:** the red wire's ring on cable C02. It feeds the control board.
- **J1:** the flex from the cells into the control board. **J8:** the lid button's plug.
- **Front stud:** the M4 earth stud on the front plate. **Lid stud:** the M4 earth stud inside the lid.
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
*README 15 · 15 min · live: both pack bars, and the main fuse block's base with its M10 nut, about 13 V, no fuse*

**Why:** after 12.3 there is energy behind every joint made in sections 9 and 11. This is the last moment to find a wrong one for free.

**Tools:** multimeter, glasses, taped tools only. Rings and watch off.

Red lead in the V socket for the voltage lines. For the resistance lines, measure voltage first: only use the ohm range where the voltage reads 0 V.

| Check | How | Limit | Reading |
|---|---|---|---|
| Module voltage | red on the main fuse block's M10 nut (lift the Kapton's edge), black on pack minus | 12.0 to 13.6 V ⚠️ my window for resting cells | `reading ____ V` |
| Fuse seat stud is dead | red on the 5191 stud, black on pack minus | 0 V <!-- src: README 8: "isolated stud design" --> | `reading ____ V` |
| DC outlet is dead | red on the SB175 contact marked +, black on the one marked − | under 1 V <!-- src: selftest.c P1, LOAD+ under 1.0 V --> | `reading ____ V` |
| Strap foot is not joined to the SB175 | ohms, strap foot bolt to the SB175 contact marked + | no beep: the contactor is open | `reading ____ Ω` |
| 5191 stud is not joined to minus | ohms, 5191 stud to pack minus | no beep | `reading ____ Ω` |
| Case is not joined to plus | volts, M10 nut to the front stud | drifts toward 0 V, not a steady 13 V | `reading ____ V` |
| Case is not joined to minus | volts, front stud to pack minus | drifts toward 0 V, not steady | `reading ____ V` |
| J2 to J7 plugged and latched | tug each housing | all six hold | `done ____` |
| J1 out, Kapton on its fingers | look | yes | `done ____` |
| B+ ring wrapped in Kapton | look | yes | `done ____` |
| Stripes on every nut below | contactor, node A, node B, 2151, 5191 | none missing, none broken | `done ____` |

**Any box outside its limit: stop, and leave the fuse in its box.** Nothing has to come off to stop here.

**If it's wrong:**
- 5191 stud reads pack voltage: something bridges the fuse seat, or the block is stacked wrongly. Look under the Kapton.
- SB175 beeps to the strap foot: the contactor is closed or welded. Pull J4, the coil plug, and measure again.
- Case reads a steady 13 V to one side: a bare spot touches metal. Find it before going on. The insulation tester doesn't go on the pack for this.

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

**Second person:** in the house, knows the emergency page.

**Have ready**
- [P9a] ×1 Main fuse, 250 A, Blue Sea 5189 (Fisheries Supply)
- [J9] ×1 Nut M6 (Bolt Depot)
- [J13] ×1 Disc spring M6 (McMaster)
- Strap (from 12.2), the 5191's own nut (from section 11), Ox-Gard, paint pen, Kapton

**Tools:** torque wrench (2.3 to 22.6 N·m), deep sockets 13 mm (stud nut) and 10 mm (foot nut), all taped to the mouth. Try each socket on its nut on the bench. <!-- src: hardware-bom.md T9; M6 DIN 934 is 10 AF -->

1. Rings and watch off, glasses on. J1 out: look. J8 out: look.
2. Cover everything except the fuse block and the strap foot with dry cardboard.
3. Peel the Kapton off the fuse seat. Leave the tape on the M10 nut if it can stay.
4. Rub a thin film of Ox-Gard on the foot's landing spot and on the underside of the strap's foot. Wipe off what stands proud. None on the fuse or the 5191 stud.
5. Fuse onto the 5191 stud, flat. The printed 250 stays readable.
6. Strap over the stud, on top of the fuse. Its foot drops over the M6 bolt at the contactor's in-bar.
7. Unwrap the B+ ring and lay it on top of the strap. Its wire leaves the way it lies by itself, not across the strap.
8. Blue Sea's nut onto the stud, by hand, two turns.
9. On the foot: disc spring, then nut, by hand, two turns. **Right way round: the hollow side of the disc faces the copper,** the raised centre faces the nut.
10. Look from the side: strap flat on the fuse, foot flat on the bar. If one end stands off, don't pull it down with a nut. Loosen, shift, look again.
11. Top nut: **7.5 N·m**. Hold the ring with a taped finger so that it doesn't turn along. Never above 8.47 N·m, Blue Sea's limit. <!-- src: docs/torque.md Blue Sea studs 7.5, max 8.47 -->
12. Foot nut: **8 N·m**. ⚠️ Our own calculation, no maker value. <!-- src: docs/torque.md strap foot -->
13. Paint a stripe over each nut and onto the copper.
14. Kapton over both nuts, and over any bare copper you can still see on the strap.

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

1. Peel the Kapton off J1's fingers, without letting them touch metal.
2. **Right way round:** the flex lies flat with no twist, as it was folded. Slide it in with two fingers, straight, until it stops.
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
*bring-up 22 · 30 min · live: as in 12.4; for a moment also the DC outlet, during the self-test*

**Why:** the board checks the cells, the coil and the precharge circuit before it may close the contactor. You check the same things with your own meter.

**Have ready:** phone or laptop; the Wi-Fi password and the website password you set when you built the firmware (section 7).

**Know this first:** the self-test itself puts pack voltage on the DC outlet for a moment, through a 10 Ω resistor. It proves the precharge works. <!-- src: selftest.c P3, 500 ms; R911 10 ohm --> Nothing may be plugged into the SB175.

1. Hands off the copper. Press the button once, short, and let go. This press only wakes the board. <!-- src: pc_ctl.c: the waking press is ignored until released -->
2. The self-test starts by itself. The front display stays black or shows only faults, because the pack doesn't know its charge yet. A dark display is not a failure here.
3. On the phone, join the pack's Wi-Fi. Its name is `bms-revB` unless you changed it. Open `http://192.168.4.1/`.
4. The page says "testing itself", then "contactor open". Under the charge it says "charge not known yet".
5. Fill in the table. Work quickly: after 10 min with the contactor open and no page open, the board switches itself off. <!-- src: pc_idle.h open_limit 10 min; an open page counts as use while open -->

| Check | How | Limit | Reading |
|---|---|---|---|
| Pair 1 | web page | 3.00 to 3.60 V <!-- src: pack_core.h PC_CELL_LO_MV 3000, PC_CELL_HI_MV 3600 --> | `reading ____ V` |
| Pair 2 | web page | same | `reading ____ V` |
| Pair 3 | web page | same | `reading ____ V` |
| Pair 4 | web page | same | `reading ____ V` |
| Page against meter, each pair | meter on the two bars of that pair | within 10 mV ⚠️ my limit; the board's own meter is good to 5 mV <!-- src: dashboard text "the meter is only good to 5 mV" --> | `worst ____ mV` |
| Pack voltage | web page and meter, B+ ring to pack minus | over 10.5 V <!-- src: PC_MIN_STACK_MV 10500 -->, both the same within 0.1 V ⚠️ my limit | `reading ____ V` |
| Cell temperatures | web page | all near room temperature, not more than 10 °C apart <!-- src: selftest.c B2: over 10 K warns, over 20 K fails --> | `reading ____ °C` |
| Current | web page | 0 A, within 2 A <!-- src: PC_IDLE_MA 2000 --> | `reading ____ A` |
| DC outlet | meter, SB175 + to − | under 1 V, 5 min after the self-test | `reading ____ V` |
| Self-test | web page: no fault; the page `http://192.168.4.1/status` for the details | passed, or incomplete with only M1 and M2 not tested: that is normal without mains <!-- src: section 7.40 --> | `____` |
| Precharge with the real inverter | the status page: step P3 of the self-test. It lifts the DC side to within 1 V of the pack in half a second, now for the first time with the inverter on it <!-- src: selftest.c P3; bench-checks.md 16b --> | P3 passed, no fault 9 or 21 | `____` |
| Fault number on the front | look at the display | none | `____` |

**Any box outside its limit: stop, and don't close the contactor.** Hold the button 10 s and let go, board off.

**If it's wrong:**
- A fault number on the front, above a red E: look it up in 14.9, the fault table.
- "Incomplete" with P checks not tested, and the DC outlet still reads over 1 V: the outlet is holding charge. The board tries again every 60 s by itself. Wait 5 min. <!-- src: selftest.c: P checks not tested when LOAD+ is 1.0 V or more, retry 60 s -->
- One pair differs from your meter by more: J1 isn't level, or a tap screw is loose. Board off, then J1 out, and look.
- P3 fails, or fault 9: something on the DC side draws current. Most likely the inverter isn't held off by its remote relay. Don't close. Section 7, inverter's remote relay.
- No Wi-Fi: go close, 1 m. The jack has no antenna yet. Still nothing: the board isn't awake, or it runs a bring-up build. Section 7.

### 12.6 First close of the contactor
*bring-up 23 · 15 min · live: from the press on, also the SB175, the 2151 fuse block, the inverter's input and the charger relay's output, about 13 V behind the 250 A fuse*

**Second person:** in the room, because this is the first time the whole power path is live.

**Why unloaded:** a mistake shows itself with the least energy behind it.

1. Look once more: nothing in the SB175, nothing in the outlet's place, no tool on the pack, cardboard over the cells, CN500 taped.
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

**Stop if:** you hear crackling, see a flash, or smell something. Press the button. If the contactor doesn't open, hands off and go to 14.8.

The design wants the contactor to release within 25 ms. ⚠️ You can't see that here. It was a scope reading on the bench in section 7. <!-- src: bringup.md step 23, step 15 -->

### 12.7 Polarity at the DC outlet, then board off
*README 15-P · 10 min · live: as in 12.6 until you open the contactor; then as in 12.4*

**Why:** a load plugged into a reversed outlet is destroyed at once. A second look costs a minute.

1. Contactor closed. Meter red on the SB175 contact you marked +, black on the other. Expect about **+13 V**. `reading ____ V`
2. Press the button once. One clack. The contactor is open.
3. Meter again, same place. It falls toward 0 V. The inverter's capacitor can hold it up for a while.
4. Hold the button 10 s and let go. The board switches off. The page stops answering.
5. Unplug J8 by its housing. Put the button away.
6. Make the label for the outside, beside the SB175: "12 V LiFePO4, 14.6 V max. Never connect another battery here." Stick it on in 12.27.

**Check:** no page, no display, SB175 under 1 V. `reading ____ V`
**If it's wrong:** reads **−13 V**: open the contactor and swap the marks on the housing, not the bars. Then check that the housing's + and − match the plug you'll use.

**You can stop here for the night.** The strap may stay in: contactor open, board off, cardboard over everything, lid resting loosely on top as a cover. Nobody else touches it.

### 12.8 Earth leads: turn them away from the lid
*README 15a · 15 min · live: strap, in-bar, B+ ring, cell bars, J1; under cardboard except where you look*

**Why:** the lid passes close to the earth rings. The model leaves 3.9 mm at the three wall rings, 4.1 mm at the front-plate ring, and 2.4 mm under the lid's top for the lid's own leads. A ring that turned while its nut was tightened uses that up. <!-- src: README 15a -->

1. Look at each earth ring near the top edge: three on the walls, one on the front stud.
2. Each lead must leave its ring pointing **inward and down**.
3. Turn back any ring that points up or outward. If a ring won't turn by hand, bend the lead, over something round of at least 9 mm. Never bend at the ring's sleeve.
4. Tie any lead that springs back outward. One cable tie, head pointing inward.

**Check:** lay a straight ruler across the top edges of the case above each ring. No ring or lead touches it.
**If it's wrong:** don't loosen an earth screw to turn a ring. The wall screws can't take a torque tool any more. Bend the lead.

### 12.9 Earth test of the case, first time
*README 16 · 40 min · live: strap, in-bar, B+ ring, cell bars, J1; all covered. The test current runs only in the case*

**Why:** if a mains wire ever touches the case, this path must carry the current that trips the breaker. The case is powder-coated, so every joint depends on a scraped or screwed contact that you can't see.

**Tools:** bench supply, 10 A with current limit (Korad KA3010D, not ordered yet; 10 A is its maximum) <!-- src: hardware-bom.md T11 -->; two leads that carry 10 A for a minute, with clips; multimeter; timer; one M3 × 6 lid screw from the bag as a probe point.

1. Supply away from the pack: set 3 V and 10 A with its leads clipped together. Then output off.
2. Clip minus to the front stud's nut. Clip it to the nut, not to a ring.
3. Run the M3 screw by hand into one lid-screw thread at the top edge of body half B. Clip plus to that screw.
4. Meter on millivolts or 2 V DC. Black probe **on the front stud itself**, red probe **on the head of the M3 screw**. Not on the clips: the clips' own resistance would count.
5. Output on. Wait 60 s at 10 A. Read the voltage. Output off.
6. Resistance is that voltage divided by 10 A. **1.0 V means 0.1 Ω, the limit.** <!-- src: README 16: 10 A, 60 s, 0.1 ohm; in-house limit -->
7. Repeat with the screw in body half A.
8. The two plates have no bare spot to clip to. Never scrape the coat for one. The rear plate sits in the path to body A, so the body A reading proves it. ⚠️ The front plate is proven only by its stud, which is pressed into it. <!-- src: README 16 and "Protective earth": chain front stud, body B, rear plate, body A -->

| Path | Volts at 10 A after 60 s | Ohms | Limit |
|---|---|---|---|
| Front stud to body B | `____ V` | `____ Ω` | 0.1 Ω (1.0 V) |
| Front stud to body A, through the rear plate | `____ V` | `____ Ω` | 0.1 Ω (1.0 V) |

Compare with 9.13 and 9.23: `____`. A joint that got worse since then is moving. The last test before mains is 12.19.

**If it's wrong:**
- The supply doesn't reach 10 A at 3 V: too much resistance somewhere. Clean and move the clips first.
- Body B fails: the joint between the front stud and body B's wall. It can be seen from above but not tightened to a value in the filled pack. The pack comes apart, back to section 9.
- Body A fails and B passes: the rear plate or one of its jumpers. The same way back.
- A finger-warm joint during the 60 s points at the bad one.

0.1 Ω is our own limit, not a maker's or a standard's for this pack. ⚠️

### 12.10 Isolate the pack and set up the lid
*README 17 · 40 min · live at the end: both pack bars, the main fuse block's stud and the B+ ring's landing place. The strap and everything behind it is dead*

**Why:** the next steps put an iron, a crimper and wire ends near the open pack.

1. Contactor open, board off, J8 out: look at all three.
2. Kapton off the strap's two nuts. Foot nut off first, then the top nut. One at a time, taped socket.
3. Lift the B+ ring off. Wrap it in Kapton at once and tuck it away from metal.
4. Lift the strap out, foot end first. Leave the fuse on its stud. Its top is live.
5. Kapton over the fuse and the stud. Two layers.
6. J1: pull it straight out. Kapton over its fingers. Lay it beside the board.
7. Lay a dry sheet of cardboard over the whole open top. Tape its edges to the case.
8. Stack boxes or books in front of the pack to the pack's own height, about 420 mm above the bench. It must not wobble. <!-- src: README 17: about 420 mm; pack 422.6 mm high -->
9. Put a folded towel on it. Lay the lid on it **upside down, its front edge against the front plate**, as if you had opened the pack forward.
10. Bring up the three free ends of the charger's mains lead (C15), from the front edge of the deck. Lay them at the inlet's hole in the lid.
11. Do they reach with no pull? The model gives about 160 mm past the plate, with about 45 mm to spare. The lid can never go down onto the bench. <!-- src: README 17: 160 mm; 45 mm spare flat (lid geometry note) -->

**Check:** red on the strap foot bolt, black on pack minus: 0 V. `reading ____ V`
**If it's wrong:** the foot still shows voltage: something bridges the fuse to the in-bar. Don't go on.

![The lid upside down on its support, front edge against the front plate, cardboard on the pack](fig/12-lid-support.png)

### 12.11 Outlet into the lid, bare
*README 17 (a) · 15 min · live: nothing at the lid; the pack under the cardboard as in 12.10*

**Why first and without wires:** it snaps in from outside with force, and wires on it would get in the way.

**Have ready**
- [X3] ×1 Lid, red, with one M4 stud (SendCutSend)
- [P13b] ×1 Mains outlet, Qualtek 738W-X2/35 (DigiKey)

1. Hold the lid in your hands, not on its stud. The stud and its thread point inside.
2. Find the square cut-out, 24.5 mm. The outlet's face goes on the **outside** (red, top) face, its lugs inside.
3. **Right way round:** the G lug, the one with the round earth slot on the face, points as in the picture. Check that C16 and the earth leads will reach their lugs.
4. Press straight down with both thumbs, on the frame, until both latches click.

**Check:** pull from inside with a finger on the body. It doesn't move. Look from inside: both latches stand out over the edge.
**If it's wrong:** it won't latch. The coated lid is 1.70 to 1.97 mm thick and the outlet takes 2.0 mm at most. Scrape the coat only where the two latches sit, inside face, and press again. <!-- src: README 17 (a) --> There is one outlet in the order.

![Outlet from inside: L, N and G lugs, latches](fig/12-outlet-inside.png)

### 12.12 Inlet into the lid, and its two solder joints
*README 17 (b) · 60 min · live: nothing at the lid. The mains lead's other end is in the charger, which isn't connected to a wall*

The lengths and sleeves are the same as in 6.26. Work from this page.

**Second person:** in the house, as in 6.26. You solder beside the open pack.

**Have ready**
- [P13a] ×1 Mains inlet, Schurter 6100-3, 3-144-633 (Newark), its 80 mm green/yellow lead already soldered on (section 6, C17)
- [S10] ×2 Button head M3 × 10 (Bolt Depot)
- [S11] ×2 Split washer M3 (Bolt Depot)
- [S12] ×2 Nut M3 (Bolt Depot)
- Glue-lined heat-shrink 1/4 inch (Qualtek Q5-3X-1/4), two pieces of 12 mm
- The mains lead's black (L) and white (N) ends: the lug's hole comes 350 mm from the tip in the charger's plug, up to 10 mm more, at the pen mark from 6.9; then 6 mm stripped <!-- src: C15 sheet: L and N 350 +10/-0, strip 6 -->

**Tools:** small torque driver (0.1 to 1.2 N·m) with the 2 mm hex bit, 5.5 mm spanner, soldering iron with a wide tip, solder, flux, tweezers, heat gun, small crocodile clip as heat sink.

**Mount it**
1. The inlet goes in from the **inside**. Its three pins look out through the lid's face. The flange lies against the inside of the lid.
2. **Right way round:** the earth pin is the one alone in the middle row. Its green/yellow lead must point toward the lid stud.
3. Screws from outside, heads outside. Inside: split washer, then nut.
4. Tighten each to **0.4 N·m**, holding the nut with the spanner. <!-- src: README 17 (b) -->

**Solder L, then N**
5. On the inlet, find L and N. They are moulded beside the lugs. Black goes to L, white goes to N. Say it aloud, then look again.
6. **Slide a 12 mm boot onto the wire now** and push it 50 mm back. Forgetting it is the classic mistake here.
7. Clean the lug with alcohol. Put a touch of flux on it.
8. The stripped end is 6 mm. Hook it through the hole in the lug and fold it back flat against the lug. The lug is 3.5 mm wide and 0.8 mm thick. <!-- src: README lid wiring; hole not dimensioned by Schurter --> ⚠️ Schurter doesn't give the hole's size. If the strands don't go through, wrap them at least half way round the lug instead. No loose strand.
9. The insulation ends within 2 mm of the lug. Hold the wire with the clip so that it can't move.
10. Heat lug and wire together. Touch the solder to the **lug**, not the iron. Take the solder away when it has run through, then the iron. Aim for about 3 s, at most 5 s. The lug sits in plastic. ⚠️ My figures.
11. Don't move it until it's dull-set. Blow on nothing.
12. Look with a magnifier: solder has run up both sides, the edges thin out to nothing, you can still see the shape of the strands. No ball, no grey crust, no spike.
13. Let it cool. **Pull 20 N for 10 s**, straight along the wire. That's a 2 kg weight. <!-- src: README lid wiring / C15 sheet: 20 N, 10 s -->
14. Slide the boot over the lug, the joint and at least 5 mm of the insulation. Shrink it from the lug outward until glue shows at both ends. Keep the hot air off the inlet's body.
15. Repeat with N.
16. The mains lead's green/yellow wire is longer, 460 mm. It isn't soldered here. It goes on to the earth splice in 12.14. <!-- src: C15 sheet: PE 460 -->

**Check:** black on L, white on N, green/yellow on earth. No bare metal visible on L or N, tug holds, boots don't slide.
**If it's wrong:**
- The joint moved, looks grey or breaks at 20 N: cut the boot off, wick the solder away, cut the wire back, strip again. Each wire can lose about 10 mm, so there is one second try. <!-- src: C15 sheet 350 +10/-0; section 6.26 -->
- Plastic round the lug is soft or has moved: the inlet is scrap. There is one in the order.

![Inlet from inside: which lug is L, N and earth; the boot over a finished joint](fig/12-inlet-lugs.png)

### 12.13 Outlet: solder the inverter's mains lead
*README 17 (c) · 60 min · live: nothing at the lid*

This is 6.27, with the solder work in full. Do it once, from this page.

**Have ready**
- [V16] ×1 Cable C16, inverter mains output (cable vendor): black and white 280 mm, green/yellow 300 mm, free ends stripped 6 mm and tinned <!-- src: C16 sheet -->
- Thin-wall heat-shrink 1/4 inch, Qualtek Q2-F3X-1/4 (from 6.1), two pieces of 15 mm
- One cable tie 100 mm (counted in 6.27)
- Outlet earth lead, green/yellow 18 AWG, cut 130 mm and stripped 6 mm at one end (6.27). It is trimmed to 120 mm at the splice

**Tools:** as in 12.12.

1. On the outlet, find L, N and G. **Right way round:** seen on the face, the **narrow** slot is L and the wide slot is N. G is the round one. Black on L, white on N.
2. Try both green/yellow wires together in the hole of the G lug: C16's and the outlet earth lead. ⚠️ Two 18 AWG wires in one lug: nobody has tried it. If they don't both go in, put one through the hole and lay the other flat against the lug from the other side, bound with one loose strand.
3. **Slide a 15 mm sleeve onto C16's black and another onto its white now.** None on the green/yellow.
4. Solder L, then N, then G, exactly as in 12.12, lines 7 to 13. The outlet's lugs are thin brass, 0.6 mm: they heat faster than the inlet's. <!-- src: lid-parts.md: 738W-X2/35 lugs t 0.6 -->
5. On G, solder both wires in one go. Pull each by itself.
6. Slide the sleeves over the L and N lugs and shrink them. This sleeve has no glue. It must reach over the insulation by several mm.
7. One cable tie round all three C16 leads, 20 mm below the lugs. Head away from the lugs.
8. The other end of C16, the 6-way plug, stays unplugged. Lay it on the towel.

**Check:** L black, N white, G two green/yellow. No strand sticks out. Each wire held 20 N for 10 s.
**If it's wrong:** as in 12.12. C16 has little spare length: every cut costs 6 mm, and it must still reach the inverter. Ask before a third try.

![Outlet lugs soldered: L black, N white, two earth wires on G, tie 20 mm below](fig/12-outlet-soldered.png)

### 12.14 Earth splice on the lid stud
*README 17 (d) · 35 min · live: nothing at the lid*

The crimp is 6.28, the same splice you practised in 6.3. Do it once, from this page.

**Why:** four earth wires meet in one ring here. Every earth in the pack hangs on this crimp and this nut.

**Have ready**
- One yellow M4 ring, TE 35605 (counted in 6.28)
- [S19] ×1 Conical spring washer M4 (McMaster)
- [S2] ×1 Thin nut M4, zinc-plated steel (McMaster)
- Four green/yellow 18 AWG wires: from the inlet (80 mm), from the outlet (120 mm), from the mains lead (460 mm), and the chassis lead (370 mm, its other end on the front stud) <!-- src: README 17 (d) and PE splice note -->

**Tools:** crimper with TE PIDG 12-10 yellow die (section 6), stripper, large torque driver (1 to 6 N·m) with the 1/4 inch adaptor and 7 mm **deep** socket.

1. Trim each to its length, measured to the middle of the ring's hole: 80, 120, 460 and 370 mm, up to 10 mm more. Strip each 7 mm. Don't nick a strand. <!-- src: sheets C15, C17 -->
2. Lay them two over two and push all four into the ring's barrel together. Every strand goes in. The insulation goes into the yellow sleeve.
3. **Right way round:** the wires leave the ring toward the inlet. The ring's tongue points the other way, toward the side with the small antenna hole. Look before you squeeze.
4. Crimp in the yellow nest, until the tool releases by itself.
5. **Pull each wire by itself with 40 N**, a 4 kg weight. <!-- src: README 17 (d) -->
6. Ring onto the lid stud, flat on the lid.
7. Spring washer. **Hollow side toward the ring.** Then the thin nut, by hand.
8. **1.6 N·m.** Hold the ring so that it doesn't turn. Paint a stripe. Write down the date and time: `____`. The 24 h wait of 12.19 starts here. <!-- src: README 17 (d) -->
9. Press the four wires down toward the lid's plate. None may stand up by more than the ring's sleeve, because the inverter's parts come close under the lid.

**Check:** continuity from the lid stud to the inlet's earth pin and to the outlet's G lug: both beep. None of the four wires turns or slides in the barrel.
**If it's wrong:** one wire pulls out: cut the ring off, cut and strip all four again. A new crimp costs each wire about 10 mm, which is all the tolerance there is: one second try. The order has 4 rings, and the trial crimps in section 6 used some.

![The splice on the lid stud: ring, washer hollow side down, nut; which way the tongue points](fig/12-earth-splice.png)

### 12.15 Button into the lid
*README 17 (e) · 10 min · live: nothing*

**Have ready:** wake button on cable C07 (from section 7).

1. Take the nut off the button.
2. Push the cable's plug through the Ø19 hole in the lid from **outside**, then through the nut. You tried this in 8.14.
3. Push the button into the hole. Nut on from inside, by hand, then a quarter turn with pliers over tape. ⚠️ No torque from the maker in our files.

**Check:** the button doesn't turn when you twist it. It clicks and springs back. Meter on J8's two pins: open, and closed while you press.
**If it's wrong:** open all the time: a solder lug of the button. Section 6, C07.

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

**If it's wrong:** L and N swapped: undo both joints and solder them again. The boots are used up. Q5-3X comes as 1.2 m, so there is plenty.

### 12.17 Mains test 2: earth, 10 A through every path
*README 17 (h) · 60 min · live: nothing in the test path; the pack's plus is live under the cardboard*

**Tools:** as in 12.9.

Same method as 12.9: supply clips on the outside, meter probes on the metal itself, 60 s at 10 A, volts divided by 10. Supply minus on the **lid stud** for the lines from the lid stud, on the front stud for the others.

1. The outlet's earth is measured through the cord, because of the shutters. Take off the cord's own earth resistance from 12.16.
2. The charger's case: probe on a bare screw head on the charger, not on paint.

| Path | Volts at 10 A after 60 s | Ohms | Limit |
|---|---|---|---|
| Lid stud to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Inlet's earth pin to lid stud | `____ V` | `____ Ω` | 0.1 Ω |
| Outlet's earth to lid stud, through the cord | `____ V` | `____ Ω`, minus cord: `____ Ω` | 0.1 Ω after subtracting |
| Body B to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Body A to front stud | `____ V` | `____ Ω` | 0.1 Ω |
| Front plate (its stud's nut) and rear plate (through the body A line) | see above | | 0.1 Ω |
| Charger's case to front stud | `____ V` | `____ Ω` | 0.1 Ω |

<!-- src: README 17 (h): list and 0.1 ohm, 10 A, 60 s -->

The inverter's case isn't in this list. Its earth arrives with C16's plug, so it is measured in 12.22.

**If it's wrong:**
- Lid stud to front stud fails: the splice crimp, the chassis lead, or one of its two nuts. All are reachable now.
- Charger's case fails alone: its earth runs only through the mains lead. Check the splice first. If the splice is good, the fault is at the plug in the charger, and deck 2 has to come out.

### 12.18 Mains test 3: insulation at 500 V
*README 17 (i) · 25 min · live: the two probe tips carry 500 V DC during the test*

**Why:** continuity finds a wrong wire. Only high voltage finds a wire that nearly touches: a strand, a nick, a melted boot.

**Second person:** in the house. The tester's current is small, but it bites.

**Tools:** insulation tester, 500 V DC, reads at least to 1000 MΩ (Multicomp Pro 72-9400A, not ordered yet). <!-- src: hardware-bom.md T10: 500 V, to 5 Gohm -->

**Never:** never between L and N. That puts 500 V across the charger's input. Never with C16 plugged into the inverter. Never on any pack copper or the control board.

1. C16's 6-way plug hangs free, touching nothing. Look.
2. No hands on the lid. Rubber or dry wood under you.
3. **Outlet side:** cord still in the outlet. At the cord's end, join L and N with a clip lead. Tester between that pair and the cord's earth.
4. Press for as long as the maker's display needs to settle, and read. Let the tester discharge the wires before you touch them.
5. **Inlet side:** join the inlet's L and N pins with a clip lead. Tester between that pair and the inlet's earth pin. Press, read, discharge.
6. Take the clip leads off.
7. **Take the cord out of the outlet and put it in another room.** Its other end fits the pack's own inlet. A cord from the pack's outlet to the pack's inlet must never happen.

| Side | Limit | Reading |
|---|---|---|
| Outlet: L with N, against earth | 100 MΩ or more | `____ MΩ` |
| Inlet, with the charger on it: L with N, against earth | 20 MΩ or more; the charger's maker gives 100 MΩ for the charger alone | `____ MΩ` |

<!-- src: README 17 (i) -->

**If it's wrong:** below the limit: stop. Damp flux is the usual cause. Clean the joints with alcohol, dry them for an hour, test again. Still low: open the boots and look for a strand.

**You can stop here.** The strap is out, J1 is out, and everything behind the fuse is dead. Cardboard on, lid left on its support or laid loosely over the pack.

### 12.19 24 hours later: earth test again, then two thermocouples
*README 16 repeat, and 19 and 20 · 60 min, after a wait of 24 h from 12.14 · live: pack bars and the main fuse's top, covered*

**Why wait:** the case's own joints are days old by now, but the splice on the lid stud is new. The earth rings press on coated metal. The coat creeps, and a joint that was good on the first day can go loose. It shows as resistance. **What requires the 24 h:** our own rule, not a maker's text. <!-- src: README 16 --> The nuts aren't tightened again. In the filled pack no torque tool reaches the wall and rear screws.

**Tools:** as in 12.9; thermometer with two wire probes, insulated tips (in no order yet); Kapton.

**Test**
1. Repeat every line that has a joint in it, with the same method.

| Path | First time | After 24 h | Limit |
|---|---|---|---|
| Front stud to body B | `____ Ω` | `____ Ω` | 0.1 Ω |
| Front stud to body A, through the rear plate | `____ Ω` | `____ Ω` | 0.1 Ω |
| Lid stud to front stud | `____ Ω` | `____ Ω` | 0.1 Ω |
| Inlet's earth pin to lid stud | `____ Ω` | `____ Ω` | 0.1 Ω |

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
2. Look with a torch along both bays, the board and the fuse blocks: wire ends, solder balls, tape, screws, washers.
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
4. One cable tie: the long chassis lead to the mains lead. [C5] ×1.

**Check:** red on the foot nut, black on pack minus: pack voltage. `reading ____ V`. SB175: under 1 V. `reading ____ V`
**If it's wrong:** as in 12.3 and 12.4.

Write down the date and time: `____`. The second tightening in section 13 is due no earlier than 24 h after this.

### 12.22 Inverter's mains plug, and the inverter's case
*README 17 (j) · 20 min · live: strap, in-bar, B+ ring, J1. No mains: the contactor is open*

1. Contactor open and board off: look. SB175 under 1 V.
2. Kapton off the inverter's plug strip CN500. Look that no scrap is left on a pin.
3. Plug C16 in. **Right way round:** it goes one way only, latch to latch. Black must be on pin 6 at the inverter's marking.
4. Bench supply again, 10 A for 60 s: from the inverter's case, on a bare screw head, to the front stud. **At most 0.1 Ω.** `____ V`, `____ Ω`. Its earth arrived with this plug, so nothing has tested it before.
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
3. Tip the lid up on its front edge against the front plate, so that you can reach both faces. Lean it back toward the pack. The antenna cable has only about 14 mm to spare. **It never carries the lid and never pulls on the board.** Your second person holds the lid.
4. Heat-shrink over the jack's hex and the first 15 mm of its cable. The flange's face, which meets the washer, stays bare.
5. The hole is the small one, 8.3 mm. Leave the coat round it.
6. One nylon washer from inside, shoulder into the hole. One from outside, shoulder into the hole.
7. Push the jack out through both from inside.
8. One small drop of Loctite on the thread, none on the nylon. No metal washer.
9. Nut outside. Hold the inner hex with one spanner, turn the nut with the other: **0.8 to 1.1 N·m**, which is two fingers on a short spanner, no more. ⚠️ The orders have no torque tool that takes an 8 mm nut. <!-- src: README 17 (k): 7 to 10 in-lb -->

**Check:** ohmmeter, jack's outer thread to the lid stud: **open.** `reading ____`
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
| Insulation, outlet side | 12.18 | 100 MΩ or more | `____ MΩ` |
| Insulation, inlet side | 12.18 | 20 MΩ or more | `____ MΩ` |
| Antenna jack to lid | 12.23 | open | `____` |
| Boots on all four mains joints | look | no bare metal | `____` |
| Charger's switch and setting | written on the record sheet in section 8 | on, taped; 2-stage; 14.2 V, within 0.05 V <!-- src: README 0a --> | `____ V` |
| Inverter's earth and neutral test | record sheet, section 8 | both legs near 60 V to earth, or a GFCI adaptor is on the outlet | `____ V, ____ V` |
| Wall cord | look | in another room | `____` |
| Fire things | look | smoke alarm, clear way out, phone | `____` |

**Any box outside its limit: stop, and leave the lid open.** Take C16 out of the inverter, then strap out as in 12.10, before you repair a mains joint.

### 12.25 Button plug, antenna cable coil, lid down
*README 17 (j) · 40 min · live: strap, in-bar, B+ ring, J1 under the lid you're holding*

**Second person:** holds the lid level, because you need both hands for the plug and the coil.

**Have ready**
- [S4] ×6 Button head M3 × 6 (Bolt Depot)
- [S5] ×6 Flat washer M3 (Bolt Depot)
- [C5] ×1 Cable tie 100 mm (DigiKey)

**Tools:** small torque driver, 2 mm hex bit.

1. Lift the cardboard out flat.
2. Second person holds the lid level about 100 mm above the pack, right way up. No higher: the button's lead is 300 mm and the antenna cable is short.
3. Plug J8. **Don't touch the button's face.** This one may be plugged with the strap in, contactor open.
4. Coil the spare antenna cable into 3 turns of 18 mm across, a thumb's width, hanging straight under the jack. One cable tie. <!-- src: README 17 (k) -->
5. Lower the lid. Watch four things: the mains loop beside the inlet, the earth leads bending over and not at a sleeve, the coil hanging free, the thermocouple wires out through the grill.
6. It must sit down by its own weight. If it stands up anywhere, lift it and look. Don't press.
7. Start all six screws with a washer under each head, two turns each.
8. Centre the lid by eye: the same gap all round.
9. **0.4 N·m** each, corner to corner. The threads tear out at 0.9 N·m. <!-- src: README 17 (j) and torque.md lid screws -->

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

1. Stick the label from 12.7 beside the SB175: "12 V LiFePO4, 14.6 V max. Never connect another battery here."
2. Beside the inlet: "Charger only. Never from this pack's own outlet."
3. Write the J1 tally and the date on the record sheet.

**Check:** meter on the SB175: under 1 V. `reading ____ V`. The page doesn't answer: the board is off.

The pack is closed, dark and off. It can stay like this. It draws about 6 µA. <!-- src: off current about 5.6 uA typ, firmware FW-4 --> The wall cord goes in for the first time in section 13.
