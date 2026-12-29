## 14. Opening it again, emergencies and faults

This section is for later: opening and closing the finished pack, changing a fuse, and what to do when something is wrong. The emergency page, 14.8, comes first. Opening takes about 45 min and closing about 2 h 15 min, because the tests are part of closing. The safe place to stop is after line 13 of 14.1: strap out, J1 out, cardboard on.

<!-- src: whole section: versions/v17-option-d/README.md step 17 "To take the lid off later", "Before you plug anything", Service and the PE chain; firmware core/pack_core.c, selftest/selftest.h. Times are the writer's estimates -->

**Two things stay true whatever you do.** The cells can't be switched off: with the strap out, both pack bars, the main fuse and the B+ ring are still live at about 13 V. And the wall cord makes the inlet, its lead and the charger live at 120 V AC for as long as it's in. Nothing inside the pack switches that off.

### 14.8 Emergencies
*hang it on the wall before the cells are joined · 5 min · live: assume everything*

**CALL 911.** Say: "Lithium battery, about 2.7 kilowatt-hours." Address: `______________________`

**WHILE YOU BUILD: cells joined, case open. No button and no switch turns the cells off.**

| What | First | Second | Leave and call 911 |
|---|---|---|---|
| **SMOKE, FIRE, hissing, popping, sparks** <!-- src: City of Calgary, lithium battery safety: leave immediately and call 911; can catch fire or explode in under a minute --> | **GET OUT. Everyone.** | **Call 911** from outside. | **NOW** |
| **TOOL ACROSS THE BARS** <!-- src: EVE LF105 rev E 5.4: metal across the poles, strong current, high temperature, injury or fire. No switch: cell bars are ahead of fuse and contactor, README. Sparks, smoke: Calgary --> | **Let go. Step back.** | **Don't touch it again.** It gets very hot. | It stays there, sparks, smokes or hisses |
| **SWOLLEN, leaking or hot cell** <!-- src: Calgary: do not handle; Canada Safety Council: never puncture; EVE rev E 5.4: smell, heat, deformation: stop using --> | **Stop. Step back.** | **Don't touch or pierce it.** | Smell, hissing, smoke, or getting hotter |

**FINISHED PACK**

| What | First | Second | Leave and call 911 |
|---|---|---|---|
| **SMOKE, FIRE, hissing, popping, sparks** | **GET OUT. Everyone.** | **Call 911** from outside. | **NOW** |
| **ELECTRIC SHOCK** <!-- src: HealthLink BC, First Aid for Electrical Burns. Button: the outlet is fed from the battery, README --> | **Don't touch them.** | **Wall cord or breaker off, and press the button.** | **Call 911 always** |
| **SWOLLEN, leaking or hot** <!-- src: Calgary: unplug first if safe. New York State DHSES warning signs: stop using, turn off, unplug, leave the area, call 911 --> | **Wall cord out,** if safe. | **Press the button.** | Smell, hissing, smoke, or getting hotter |
| **SHORT on the outlet's cable** <!-- src: EVE rev E 5.4; contactor opens on any press, pc_ctl.c --> | **Let go. Step back.** | **Press the button.** | Sparks, smoke or hissing |
| **WATER in or around it** <!-- src: BC Hydro, floods: main switch only if the building is dry, stay out of flooded areas with live wires; using that for one breaker is our reading. US Fire Administration, battery safety after flooding: disconnect from chargers; smoke, gas, popping, hissing: safe distance and call --> | **Don't touch wet mains parts.** Breaker off, if you and the panel are dry. | **Then wall cord out.** | Smoke, gas, popping or hissing |

- **Button does nothing:** load off at its own switch, wall cord out. <!-- src: 16.1: the contactor may stay closed if the firmware hangs; both act without the board -->
- **Fire:** don't move it, don't open it, don't go back in. It can catch fire again. The smoke is poisonous. <!-- src: Canada Safety Council: don't handle or move; Emergency Response Guidebook 2024, Guide 147: may reignite up to weeks later, toxic gases, hydrogen fluoride -->
- **Shock, can't switch it off:** stand on something dry, push them away with **dry wood**. No response: **CPR**. <!-- src: HealthLink BC -->
- **Cell liquid:** on skin, running water at once. In an eye or the mouth, lots of water, then a doctor at once. <!-- src: EVE LF105 rev E 5.4 -->
- **Burn:** rinse with water. Serious: 911. <!-- src: HealthLink BC -->
- **Wet pack, no smoke:** out of the house, away from anything that burns. Tell the fire department. <!-- src: US Fire Administration, battery safety after flooding -->

### 14.1 Open the pack
*README 17, "take the lid off later" · 45 min · live: at the start everything; after line 11 only the pack bars, the main fuse's top, the flex and the parked B+ ring*

**Why this order:** the contactor may break a load current, a plug never should. And a mains cord left in is the one thing here that can kill you.

**Have ready:** a box or stack of books **about 370 mm** high beside the converter-side wall, with two strips 10 mm thick on it, as in 12.10; dry cardboard; Kapton; snips; two 8 mm spanners; 2 mm hex bit.

1. **Wall cord out of the wall, then out of the inlet.** Put it in another room. Switch every load off at its own switch.
2. One press: the contactor opens, one clack. No clack: 14.11. Then hold the button 10 s and let go: the board is off.
3. Only now unplug the DC outlet and whatever is in the mains outlet.
4. Meter on the SB175: wait until it's under 1 V. That can take 20 min. ⚠️ With a 1 kΩ resistor clipped across the two contacts it takes about 15 s. `____ V`
5. Rings and watch off, glasses on, tools taped. Unscrew the antenna, holding the jack's nut with a spanner.
6. Take out the six lid screws. Keep the washers.
7. Lift the lid's antenna side about 80 mm. Snip the cable tie on the antenna coil and let the coil out.
8. Hold the jack from inside, take its nut off, and leave the jack on its cable. Wrap it in Kapton at once: its metal is pack minus. Keep the two nylon washers.
9. Lift the whole lid 100 to 150 mm, level. Unplug C16 from the inverter and J8, by their housings. Then turn it over sideways, like an opened book cover, upside down onto the box beside the converter-side wall, about 5 mm off it. Lay Kapton on that wall's top edge first. It stays on two leads, the mains lead and the chassis lead. **Never down onto the bench.** <!-- src: README 17 (b), the same position as in 12.13 -->
10. Strap foot nut off, then the top nut. One at a time, taped socket. Lift the B+ ring off and wrap it in Kapton at once. Lift the strap out. Two layers of Kapton over the main fuse.
11. J1 straight out. Kapton over its fingers.
12. Only now any of J2 to J7, if you need to. **J4, the contactor's coil, comes out first.** It sits about 70 mm from J3. J3's close neighbour is J5, only 1.2 mm away: read the label twice. <!-- src: pin-check-AH; 11.20 -->
13. Cardboard over everything you aren't working on.

**Check:** red on the strap foot bolt, black on pack minus: 0 V. `____ V`
**If it's wrong:**
- SB175 is back at pack voltage a minute after you take the resistor off: the contactor may be welded. Go on, but treat everything behind it as live until line 10, and test the contactor afterwards.
- The lid comes up on one side only: something is caught. Lower it and look with a torch. Don't pull.

If you only want to tighten nuts, as in 13.10, stop after line 9: the strap and J1 stay in.

### 14.2 Close the pack
*README 17 (j), closing again · 135 min · live: pack bars from the start; strap, in-bar and B+ ring from line 3*

**Second person:** holds the lid in line 8.

1. Clean and count as in 12.20.
2. If you touched a mains or earth joint: repeat 12.16 to 12.18 now, before the strap goes in. J2 to J7 in, each with its tug. J1 and J8 still out.
3. Strap and B+ ring as in 12.21: thin Ox-Gard film on the foot, both nuts by hand first, then **7.5 N·m** on top, **8 N·m** on the foot, stripes, Kapton. <!-- src: docs/torque.md -->
4. **Then J1,** straight and level. One more on the tally. Over 15 of its 20: plan a new flex.
5. Foot nut to pack minus: pack voltage. SB175: under 1 V. `____ V, ____ V`
6. C16 into the inverter, latched. Inverter's case to the front stud, 5 A for 60 s: at most 0.1 Ω. `____ Ω`
7. Antenna jack as in 12.23, with its two nylon washers. Jack to lid: **open.** `____`
8. J8, coil the antenna cable with a new tie, lid down, six screws at **0.4 N·m**, as in 12.25.
9. Antenna on, by hand, as in 12.26. Lid screw to antenna: open. `____`
10. A lid screw's head to the inlet's earth pin: a beep.
11. Wake it and check as in 13.2 and 13.3, then the outlet's two slots to earth as in 13.6 line 4, before any wall cord or load.

**Check:** 13.2 and 13.3 pass.
**If it's wrong:** a cell reading that was good before is missing: J1. Open again. That costs an evening, so look at J1 from the side before the lid goes on.

### 14.3 Change the 50 A inverter fuse
*own step from README "Fuses and live parts" · 60 min, plus opening and closing · live: pack bars, main fuse, B+ ring parked*

**What it does:** it protects the inverter's leads. When it blows, the outlet is dead, the DC outlet still works, and the pack shows fault 22 or 23. <!-- src: E_CLOSE, E_DROP texts -->

**Before you press the button again** after fault 22 or 23: unplug the DC load and check this fuse. If power is lost, the pack forgets the fault and looks normal. One press then closes the contactor onto an outlet that wasn't precharged. <!-- src: README "Pack switched itself off" -->

**Have ready:** Blue Sea 5177, 50 A. ⚠️ There's no spare in the orders: about 2 days of shipping.

**Which one:** the 2151 double block, the stud **next to the SB175**. The one next to the contactor is the charger's.

1. Open the pack to line 13 of 14.1, strap out.
2. Volts on that stud to pack minus: under 1 V. The inverter's capacitor can hold charge. If it's higher, clip the 1 kΩ resistor across the SB175. Never short it.
3. Ohms across the fuse, from its stud to the 2151's bar. A good fuse beeps. Open means blown.
4. **Find out why before you fit a new one.** Ohms from the inverter's plus lead to its minus lead, fuse out. A steady reading near 0 Ω is a dead inverter. A reading that climbs is its capacitor filling up: good.
5. Move the inverter's plus lead to the outlet and the antenna cable aside. They lie over this fuse.
6. Nut off. Lift off, in this order, and lay them out: the board's LOAD+ ring, then both red inverter rings. Then the fuse.
7. New fuse, both red rings, then the LOAD+ ring on top. Nut by hand, **7.5 N·m**, never over 8.47 N·m. Stripe.

**Check:** ohms across the new fuse: a beep. Tug each ring.
**If it's wrong:** the second fuse blows too: don't fit a third. Leave the inverter unplugged, its rings taped, and use the pack for 12 V and charging only.

![The double fuse block: which fuse is the inverter's, which the charger's, and the order on each stud](fig/14-2151-fuses.png)

### 14.4 Change the 30 A charger fuse
*own step · 45 min, plus opening and closing · live: as in 14.3*

**When:** the wall cord is in, the charger relay clicks, but no current flows. Everything else works.

**Have ready:** Blue Sea 5175, 30 A. ⚠️ No spare in the orders: about 2 days.

1. Open to line 13 of 14.1.
2. The stud **next to the contactor**. Volts to pack minus under 1 V, then ohms across the fuse.
3. Move the board's LOAD+ wire aside. It lies beside this fuse.
4. Nut off, the charger lead's lug off, fuse out. New fuse, lug, nut: **7.5 N·m**, stripe.

**Check:** a beep across the fuse. After closing: 13.7 from line 7, about 20 A in.
**If it's wrong:** it blows again: the lead from the relay touches something, or the charger is faulty. Look along the lead first.

### 14.5 Change the 250 A main fuse
*own step · 60 min, plus opening and closing · live: main fuse block's M10 nut and lower face, pack bars*

**When:** the pack is completely dead. No page, no display after a press, SB175 at 0 V, but the cells still read about 13 V at the pack bars.

A blown main fuse means there was a short, or a very long overload. **Don't replace it until you've found the place.** Look for black marks, melted Kapton, a bent bar, a tool mark.

**Have ready:** Blue Sea 5189, 250 A. ⚠️ No spare in the orders: about 2 days.

1. Open to line 11 of 14.1.
2. **Check the contactor:** ohms from the strap foot bolt to the SB175's + contact. It must be open. A beep means its contacts have welded: the pack is out of service until there is a new contactor. ⚠️ Nobody has shown that this contactor survives the time the fuse needs to clear a short. <!-- src: docs/fuses.md section 7 -->
3. Ohms from the SB175's + to its −: not near 0 Ω.
4. Lift the old fuse off the stud. The block under it is live.
5. New fuse on the stud. Then the strap as in 12.21.

**Check:** voltage at the strap foot equals the pack bars', within 0.05 V.
**If it's wrong:** open again: stop. Take the strap out and go to 14.7, lines 3 to 7.

### 14.6 Small fuses on the boards
*own step · 30 min, plus opening and closing · live: with the B+ ring parked, none on the board*

| Fuse | What it feeds | When it's blown | Spares in the orders |
|---|---|---|---|
| F201, 5 A, 5 × 20 mm, Schurter 0001.2511 | the control board | the board never wakes, but the strap foot has pack voltage | 2 |
| F202, 2 A, 5 × 20 mm, Schurter 0001.2507 | the wire that watches and precharges the outlet | fault 9, 20 to 23 with a healthy pack; precharge never works | 2 |
| LEDF1, 5 A, soldered on the LED board | the front display | display dead, page works | 0 |

<!-- src: parts.csv F201, F202 (3 bought, 1 used), LEDF1 (1 bought); fault texts E_DROP, E_PRE_OPEN in pack_core.c -->

1. Open to line 11 of 14.1. F201 is dead only with the B+ ring off. F202 can still hold the inverter's charge: measure it to pack minus first, under 1 V.
2. Pull the fuse with plastic tweezers. Ohms across it.
3. Fit the same type and the same value. Never a bigger one, never foil.

**Check:** a beep across the fuse in its clips.
**If it's wrong:** it blows again at once: something on the board is shorted. Leave the ring off. That's a job for section 7.

### 14.7 After a drop or a hard knock
*README "A dropped pack is out of service" · 180 min · live: assume everything, until line 3*

**Why:** the frame is designed for 5 g, about a hard set-down. A fall of 100 mm is more. The damage is inside, where you can't see it. <!-- src: README -->

1. Don't pick it up at once. Wall cord out of the wall. Loads off at their own switch. Button: contactor open, board off. Unplug everything.
2. Watch it for 30 min, outdoors or on a concrete floor if you can carry it safely: smell, hiss, smoke, warmth. Anything at all: 14.8. ⚠️ The time is mine.
3. Open it to line 13 of 14.1. Lift the lid slowly: something may be loose.
4. Read every cell pair with the meter, and compare it with the last good record. A pair that's more than 20 mV lower than the others: stop. ⚠️ My limit.
5. Look at, in this order: the clear floor sheet under the cells for cracks and wet spots; each cell's edges and corners; the cell posts for tilt; every stripe; every ring and crimp; the boards' posts; the case's corners.
6. Measure the module's length at the end plates and compare it with your build record: `____ mm`, then `____ mm`.
7. Repeat the mains tests, 12.16 to 12.18, and 13.6 line 4 at the next start.

**Check:** no crack, no tilt, no moved stripe, every pair as before.
**If it's wrong:** a dented, wet or tilted cell never goes back into use. The pack stays out of service.

### 14.9 Fault table
*look up the number on the front, above the red E · 10 min · live: nothing outside, but the SB175 and the outlet may be*

**First, always:** write down the number, the time and what you were doing. Then look at the page: it says the reason in words. After a restart it still names the last fault.

**To clear a fault:** find the cause first. Then hold the button 3 to 10 s and let go. That also repeats the self-test. A short press shows the number again for 5 s. <!-- src: st_button.h long 3 to 10 s; pc_ctl.c -->

**Faults with a number**

| No. | Means | Most likely | How to tell, and what to do |
|---|---|---|---|
| 1 | the board didn't start cleanly | a reset during the start | off, wait 1 min, on. Comes back: section 7 |
| 2, 5 | the supply for the coil drivers is off | the cell-monitor chip isn't set up, or both coil circuits read dead | section 7, the chip's settings |
| 3 | the cell-monitor chip's stored settings are wrong | the chip was never programmed | **did fault 14 come first? Then this is still fault 14:** after a restart the board shows 3 instead. Do what 14 says. Otherwise section 7. Don't work around it: the hardware limits live there <!-- pcb 2830: E_X2 standing, then a restart, shows E_OTP --> |
| 4 | something is out of range at the start | a pair under 2.50 or over 3.65 V, or the cell temperatures over 20 °C apart <!-- src: selftest.c B2 --> | compare each pair with the meter. If the meter is fine: J1 |
| 6 | contactor's coil circuit | J4 not seated, a coil splice open | off, open, J4 out, ohms over the coil against the bench record |
| 7 | charger relay | J6, or the relay stuck; or current flows with the relay off | **pull the wall cord.** If current still flows in, the relay is welded |
| 8 | an output chip doesn't answer | board | section 7 |
| 9 | the outlet didn't come up in 0.6 s, twice | **a load was on when you closed** | unplug everything, clear, close again. Still 9: F202, 14.6, or the inverter's remote relay |
| 10 | the LED board's supply | the cable to the LED board, or LEDF1 | the pack is safe. Fix it at the next opening |
| 11 | inverter's remote switch | J7 or the relay on the board | the outlet may be on or off. Treat it as live |
| 12 | current sensor doesn't agree with itself | shunt lead | see 19 |
| 13 | insulation monitor | the chassis lead on the board | don't use the wall cord until 12.17 is repeated |
| 14 | the contactor's coil was still driven, or current flowed, after opening | a shorted driver, or welded contacts | can't be cleared by the button. The board shuts itself off. After a restart it can show 3 instead of 14: the fault is the same. Loads off, wall cord out, open the pack, strap out. Check the contactor as in 14.5, line 2 |
| 15 | current flows with everything open | **welded contactor**, or another source on the DC outlet | unplug the outlet with the load off. SB175 still at pack voltage: welded. Strap out |
| 16 | the cell-monitor chip tripped | a pair under 2.78 V, a short, or heat | clears only once every pair is at 3.00 V or more. See "empty pack" below |
| 17 | the board can't read the cell-monitor chip, or the four pairs added up and the chip's own pack voltage are over 0.6 V apart | the page's words say which. Apart: a tap wire or J1. Under load ⚠️ perhaps the inverter's ripple | not readable: off, on; comes back: section 7. Apart: contactor open, each pair with the meter against the page, then J1 and the tap screws <!-- src: pack_core.h PC_TXT_SUM; firmware 2153 --> |
| 18 | the precharge gate supply | board | section 7 |
| 19 | current sensor lost | shunt lead or the shunt's own board | open, shunt plug and lead. The pack doesn't close without it |
| 20 | the shunt reports overcurrent | a very big load or a short | unplug everything before you clear. Look at the load's cable |
| 21 | the outlet's voltage jumped during precharge | F202 open, or its wire off | 14.6 |
| 22 | the contacts didn't close | **the 50 A fuse is blown**, or the contactor didn't pull in | **don't press again yet.** Unplug the DC load, check the 50 A fuse, 14.3 |
| 23 | the outlet fell while closed | **the 50 A fuse is blown**, or the contactor dropped out, or F202 | the same as 22 |
| 24 | too hot or too cold | cells over 60 °C or under −20 °C, board over 70 °C; or a sensor off | let it cool. One sensor alone at a silly value: J1 or the sensor |
| 25 | a pair reached 3.65 V | the charge didn't stop in time, or a foreign charger on the DC outlet | **pull the wall cord.** Don't charge again before you know why the 3.60 V stop didn't work |

<!-- src: fw/selftest/selftest.h st_code_t 1 to 25; pack_core.h limits; pack_core.c fault texts; BQ CUV 2.78 V, clears at 3.00 V per cell -->

**It won't close, and there's no fault.** The page gives the reason:

| The page says | What it means | What to do |
|---|---|---|
| cell outside 3.00-3.60 V | one pair is too empty or too full | too full: leave it for an hour, it usually sinks below. Too empty: see "empty pack" |
| stack under 10.5 V | the pack is empty, or a sense wire is off | meter on the SB175 doesn't help: open and measure the bars |
| current with everything open | over 2 A flows although all is open | treat it as fault 15 |
| shunt not fresh | current sensor | fault 19 |
| LOAD+ above B+: an outside source on the output | a charger or battery is on the DC outlet | unplug it |
| self-test not passed | it's still running, or the outlet holds charge | wait 5 min, loads unplugged |
| BQ safety status not clear | the chip has tripped | fault 16 |
| no BQ sample | the chip isn't answering | fault 17 |
| 8 h of charging without getting full: stopped | the charge took too long, or several charges together did | 13.8, "The pack stops after 8 h" |
| Not closed: the pack may have been charging when it switched off | you switched off during a charge, and the board first has to see that the charger's relay really opened | cord out of the wall, wait 5 s, press again. With the cord in it takes 17 to 48 s ⚠️ (simulated). Still not: leave the cord out up to 15 min, then press |
| Don't use the pack. The contactor opened under charge current | the charger's relay was stuck when the contactor opened | cord out of the wall. 14.12 |
| Store a measurement | the pack opened five times on a fault or a restart while charging. The relay was fine, and nothing is locked | at the next service, measure as in 14.12 |

<!-- src: pack_core.c close refusals; limits PC_CELL_LO_MV 3000, PC_CELL_HI_MV 3600, PC_MIN_STACK_MV 10500, PC_IDLE_MA 2000, PC_LOAD_OVER_MV 300 -->

**No number at all**

| What you see | Likely | How to tell | What to do |
|---|---|---|---|
| Nothing happens on a press | J8 off, F201 blown, main fuse blown, strap out | press for 1 s, then look for the Wi-Fi name | open; volts at the strap foot, then F201 |
| Front black, page works | the charge isn't known | page says "charge not known yet" | nothing. A full charge that ends by itself fixes it |
| Front black after a full charge too | one pair stopped the charge | page shows one pair ahead | several full charges. It balances slowly, about 42 h per 1 % |
| Page gone, pack still running | phone changed its Wi-Fi, or you're too far | press: the display lights | go nearer. The button always works |
| It switched off by itself | 60 min without a load, or 10 min open | nothing in the page's last fault | press. If you **don't know why** it opened: check the 50 A fuse first, 14.3 |
| Contactor opens under load, no fault | more current than the step for 2 s (40 A after every start), or a pair under 2.90 V for 5 s | page: the current step, last pair voltages | a smaller load, or raise the step as in 13.11, never above the white label. Or charge it |
| Outlet dead, DC outlet works, no fault | the firmware hasn't switched the inverter on, or the inverter's own protection | 13.5 | unplug the load, contactor open for 10 min, close again |
| Lamp flickers or stays off | the inverter's saving mode | a bigger load works | use a bigger load |
| Inverter stops after a while | too hot | probe or hand: lid hot at the DC end | cool down, stay under 250 W |
| Wall cord in, nothing charges | contactor open; or full; or cells under 4 °C or over 48 °C; or a stop in the last 10 min | page | close the contactor, wait 10 min |
| The page asks for the contactor's voltage drop and nothing closes | the contactor opened against charging current, because the charger's relay was stuck | the page | wall cord out, don't use the pack, 14.12 |
| Relay clicks, no current | 30 A fuse, or charger's switch | page: "AC lost? re-checking" | 14.4 |
| Charging pauses and starts | board over 45 °C | page | more air. It goes on by itself under 40 °C |
| Breaker or GFCI trips | mains to earth | only with the cord in | don't try again. 12.17 and 12.18 |
| SB175 live long after opening | inverter's capacitor, or welded contacts | page warns 15 min after opening | wait 15 min. Still up: fault 15 |

<!-- src: PC_UV_MV 2900/5000 ms; pc_idle 60 and 10 min; PC_CHG windows; PC_STOP_HOLD_MS 600000; PC_DEAD_MS 60000; pc_live.c weld warning after 15 min; README 20: 250 W -->

**Empty pack.** The pack opens at 2.90 V, and won't close again before every pair is at 3.00 V. The wall charger only charges with the contactor closed. So:
1. Loads off. Leave it for an hour. The voltages come back up by themselves after a load.
2. All pairs at 3.00 V or more: close, and put the wall cord in **at once**.
3. Still under 3.00 V: don't feed the DC outlet from another charger. ⚠️ There's no procedure for this in the design yet. Leave the pack off and ask.

**Check:** fault cleared, self-test passed, and you know the cause. "It works again" isn't a cause.

### 14.10 Earth joints and front plate: what you may loosen
*README service note · 10 min · live: only with the wall cord out and the strap out*

- The earth path runs in series: inlet, lid, front stud, body half B, rear plate, body half A. Taking the front stud's nut off disconnects the rest of the case. <!-- src: README Service and the PE chain -->
- The front plate slides forward 30 mm at most, after its 7 screws are out. Its earth lead goes tight at 32.8 mm.
- Front stud's nut **1.6 N·m**, plate screws **1.0 N·m**. <!-- src: docs/torque.md -->
- The wall and rear earth joints can't be tightened to a value in the filled pack. If one fails, the pack comes apart to section 9.
- After any earth joint was open: repeat 12.17, and again 24 h later. The 24 h are our own rule.

**Check:** every line of 12.17 under 0.1 Ω before the wall cord goes back in.

### 14.11 The contactor won't open, and what to do after an emergency
*own step · 30 min · live: assume everything*

**The contactor won't open**
1. Switch the load off at the load. Wall cord out of the wall. **These two end the current whatever the board does.**
2. Hold the button 10 s and let go. Still closed: on the page, Pack control, open the contactor.
3. Still closed: leave the DC outlet alone until no current flows. With the load off, unplug it.
4. The contacts are welded, the board's program hangs, or the coil's black wire is pinched against pack − or the case. ⚠️ Either way, treat the SB175 and the mains outlet as live. Open the pack as in 14.1. The strap comes out with **no current flowing**. Then 14.5, line 2.

**It smelled or got warm, and it's over**
1. Cord out, loads out, contactor open, board off.
2. Leave it alone for a night, where it can't set anything on fire. ⚠️ The time is mine.
3. Then 14.1. Look for brown or black at every joint.

**A cell is swollen, or a tool lay across bars**
1. Don't charge it, don't use it. The clamp stays as it is. <!-- src: Health Canada, lithium-ion battery safety: don't use swollen or damaged batteries -->
2. That pair and its bars are suspect: 14.7, lines 4 to 7. ⚠️ How to get a tool off the bars isn't in this plan, because no source we found says how.
3. A swollen, dented or leaking cell never goes back into use. Phone the recycler before you move it: damaged cells need special handling. <!-- src: Canada Safety Council: contact the collection provider before transporting -->

**It got wet**
1. The cells' maker forbids putting a cell under water. A pack that stood in water is out of service. <!-- src: EVE rev E 5.4; second sentence our rule -->
2. Only splashed: open it to line 13 of 14.1, dry it for days without heat, and repeat 12.16 to 12.18 before any wall. The meter check can't prove that a joint is dry inside: GFCI outlet only, as always. ⚠️ Our own rule.

**Check:** you know the cause. If you don't, the pack stays off.

### 14.12 The page asks for the contactor's voltage drop
*own step · 300 min, a guess ⚠️ · live: cell bars, pack bars, main fuse block's lower face; on the bench 12 V on the coil*

**When:** the contactor opened while the charger was still pushing current, because the charger's relay was stuck. The page locks the pack until you type in a measured value. <!-- src: firmware 2085, 2096; gv14-driver.md section 13 -->

**Why:** opening against current wears its contacts, and worn contacts get hot. In the pack its studs can't be reached safely with current flowing, so it comes out.

**Have ready:** a 12 V DC adapter, 5 A or more ⚠️ **not in the orders, buy it now**; bench supply; two ring lugs M8 on thick leads; multimeter with a mV range and two small clips; two solder sleeves as in 6.25. <!-- src: gv14-driver.md section 14 -->

**Second person:** in the room while the pack is open.

**Take it out**

1. Open the pack to line 13 of 14.1. The strap is out, J1 to J7 are out, every live part is covered.
2. Take the parts out in the reverse order of section 11, from 11.20 back to 11.7: leads, relay, deck 2, main fuse block, main − joint, power bay. **Before each one, meter from it to pack minus.** The contactor's two nuts are under the bay plate; that's why the bay has to come out. <!-- src: 9.16 line 5 -->
3. Cover the main fuse block's bolt and the main − bolt at once, each with its own cap.
4. Cut the contactor's own two leads beside the solder sleeves, on the cable's side. Undo its two nuts in turns. Lift it out.

**Measure it, on the bench, nothing else on its studs**

5. Bench supply off, set to **2 V, 5 A**. Its leads to A1 (+) and A2 (−) with the ring lugs under nuts.
6. The meter's clips on the **bare ends of the studs**, not on lugs or nuts. Range: mV.
7. Adapter into the wall first, **then** clip it to the contactor's own leads, red to plus, black to minus. It must get its voltage at once. One clack.
8. Bench supply still off. Zero reading: `____ mV`
9. Bench supply on. It shows 5 A at well under 2 V. Wait 10 s: `____ mV` at `____ A`
10. Bench supply **off first**, then the adapter off.
11. Repeat lines 7 to 10 twice. Each time: the reading less its zero, divided by the amperes. Keep the highest: `____ mΩ`

**Check:** at most **0.34 mΩ**, which is 1.7 mV at 5 A. The maker's limit is 0.40, 2.0 mV, but a hand meter can be off by a good part of the rest. A new one has about 0.30. <!-- src: Sensata GV14 sheet: contact resistance 0.3 typ, 0.4 max -->
**If it's wrong:**
- Above 0.40: worn out. Fit a new one, and measure it the same way before it goes in.
- 0.35 to 0.40: this meter can't tell. Measure again with a finer one, or replace the contactor.
- Under 0.05: the clips aren't on both studs.
- The supply sits at 2 V: the contacts are open, or a lug is loose.

**The charger relay has to go too.** Its contact stuck, and that is what caused this. Fit a new one and test it as in 8.7. ⚠️ No spare in the orders.

**Put it back**

12. Contactor onto the bay as in 9.16, splice its leads as in 6.25, bay checked as in 9.19.
13. Section 11 again from 11.7, with every check in it. Then section 12, from 12.1 on.
14. On the page: Pack control, "Unlock the contactor". Type in the millivolts (the reading less its zero) and the amperes, from the run with the highest result. It takes 9.5 to 40 A and 0.05 to 0.40 mΩ. Then "Yes, store it". The lock clears. <!-- src: pc_webctl.c WC_R_AMPS, WC_R_METER, WC_R_OHMS; dashboard dialog unlock -->

**Stop if:** the contactor doesn't open every time in lines 7 to 10. Don't build it in, whatever the value says.
