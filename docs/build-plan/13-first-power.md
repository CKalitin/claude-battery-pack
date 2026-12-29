## 13. First power

At the end of this section the pack has run a load, charged from the wall to full, run 400 W for an hour, and had its joints tightened a second time. Section 12 must be finished, with every box of the gate in 12.24 inside its limit. Your hands are busy for about 10 h in all. The waits are longer: the first charge takes about 7 h, never more than 8 h, and you stay with it. After each step you can stop: one press opens the contactor, 10 s on the button switches the board off, and the wall cord goes in another room.

<!-- src: whole section: versions/v17-option-d/README.md steps 19 and 20, "Before you plug anything"; bringup.md steps 22 to 24; firmware core/pack_core.h and .c. Times are the writer's estimates -->

**Nothing in this section has ever been done, not with this pack and not with another one like it.** The firmware has only run in simulation. ⚠️ So the first line of every step is a small experiment, and the stop condition is part of it.

**Always at hand:** the button (any press opens a closed contactor), the wall cord's plug where you can reach it without leaning over the pack, a phone with the page open, the record sheet, a smoke alarm in the room, a clear way out. The pack stands on something that doesn't burn, with nothing on or beside it that does.

**Two ways to end a current that don't need the board.** The button only works while the board's program runs. If the program hangs, its watchdog opens the contactor within about 1 s, measured in section 7. A chip that is stuck but still answers its watchdog isn't covered: then the contactor stays closed. ⚠️ <!-- src: 16.1 --> So in every step you can also do this:

1. **Current out: switch the load off at the load.** That's why every load here needs its own switch, within reach and away from the pack.
2. **Current in: wall cord out of the wall.**

If the page stops for more than 2 min, or a press does nothing, do it at once. Don't pull the SB175 plug while current flows. Go on in 14.11.

### 13.1 What the pack shows you, and how to talk to it
*read first · 15 min · live: nothing outside*

**The button**

| You do | It does |
|---|---|
| Short press, under 1.5 s, board off | wakes the board; the self-test runs by itself |
| Short press, board awake, contactor open | closes the contactor |
| **Any press while closed or closing** | **opens the contactor at once** |
| Hold 3 to 10 s, then let go | clears a fault and runs the self-test again |
| Hold 10 to 30 s, then let go | opens the contactor first, then switches the board off |
| 1.5 to 3 s, or over 30 s | nothing |

<!-- src: st_button.h and pc_ctl.c: short 30 ms to 1.5 s; long 3 to 10 s; off 10 to 30 s; any press opens -->

**The front display**

- It sleeps. It lights for 30 s after a press, a change of state or a new fault. <!-- src: pc_led.c, 30 s -->
- It shows the charge as a filled area, white, or amber under 15 %.
- **It stays black as long as the pack doesn't know its charge.** That is so until the first full charge. A black display in 13.2 to 13.6 is normal.
- A fault shows a number above a red E. The numbers are in 14.9.
- ⚠️ Nobody has seen it light up in the pack. It may be upside down or mirrored. Write down what you see.

**The page**, `http://192.168.4.1/` on the pack's own Wi-Fi

- State in words: "testing itself", "contactor open", "nothing running" (closed, no load), "stopped by a fault".
- Four pair voltages, current, temperatures, warnings.
- "Pack control" has the same three actions as the button. It also sets the current step (13.11) and lets charging go on after 8 h (13.8). It needs the website password and asks once more before it acts.
- `http://192.168.4.1/status` and `http://192.168.4.1/log` give the raw details.
- The page keeps a history, but only with the board on. Your written numbers are the record.

**It switches itself off:** after 60 min closed with no load, or 10 min open. The page warns in the last 5 min. <!-- src: pc_idle.h, FW-4: closed 60 min, open 10 min, PC_IDLE_WARN_MS 300000 --> A load that is on already when you close, and under about 1 A, counts as the pack's own draw and is cut off after 1 h too. <!-- src: ask-autooff.md, known limit -->

**Normal, though it looks alarming**

| You see | Why |
|---|---|
| Nothing at all until you press | the board sleeps |
| Front dark, no fault | the charge isn't known until the first full charge |
| "charge not known yet", no time left, empty history | the same |
| "Insulation monitor not calibrated" | it has no zero yet |
| "Current limit 40 A" | the program allows 40 A after every start. You raise it step by step in 13.11, not before |
| The outlet still at pack voltage after the contactor opened | charged capacitors in the inverter |

<!-- src: firmware answers 24 Dec item 3 --> A number above a red E is never normal. It's a real fault.

**"Contactor open" doesn't mean the terminals are dead.** The inverter's capacitors can hold the SB175 near pack voltage for minutes, about 20 min down to 1 V. ⚠️ Calculated for 4.7 mF. **Measure before you touch or connect anything.** <!-- calc: 100 k x 4.7 mF x ln 13.2 = 1213 s -->

**What you may plug into the SB175**

When you press to close, the pack first fills the capacitors of whatever is connected, through a 10 Ω resistor. It does that in at most eight short pulses, and then for 0.6 s, with one retry. If the voltage doesn't come up, the contactor stays open. <!-- src: pack_core.h PC_GATE_MAX_PULSES 8, PC_GATE_LO_MV 3000, PC_PRE_TIMEOUT_MS 600; one retry per press -->

| Your load | Fine? |
|---|---|
| Heater, bulb, anything with its own switch, **switched off while you close** | yes |
| Electronics with up to about 3 mF at the input, switched off | yes |
| 3 to 8 mF | probably. Try it: at worst it's fault 9 or 21 and the contactor stays open |
| Over 8 mF: a big second inverter, an amplifier with a capacitor bank | no. The pack won't close |
| Anything that's **on** while you close, even a 1 W lamp | no. It drains the capacitors between the pulses |
| Anything with capacitors, plugged in while the contactor is **closed** | no. Nothing limits the inrush then: a spark at the contacts |
| Another battery or a charger | never |

⚠️ All calculated, never measured. The inverter inside is assumed to take 4.7 mF of the total. Its maker doesn't publish it. You measured it in 12.5.
<!-- calc: gate needs LOAD+ > 3.0 V after 8 x 5 ms through 10 ohm: C_total = 0.040 / (10 x -ln(1 - 3/B)) = 13.9 mF at 12.0 V, 15.5 at 13.2 V, 17.4 at 14.6 V. Minus 4.7 = 9; with R +5 % 8.5, so 8. Worst case: pump delay 7 ms (bench-checks 16d limit) leaves 3 ms per 10 ms burst: 0.024 / (10.5 x 0.2877) = 7.9 mF, minus 4.7 = 3.2, so 3. Self-test P3 alone (0.5 s to within 1 V) would allow 18.6 to 20 mF; the often quoted 17 mF is 0.5 s / (3 x 10 ohm) and isn't the limit. Load draw: at 3 V one pulse brings (13.2-3)/10 x 5 ms = 5.1 mC per 405 ms = 12.6 mA average; a 1 W 12 V lamp is about 83 mA.
R911 Vishay AC05: 5 W, overload 10 x P for 5 s = 250 J (power-train.md section 9); one time-out into a dead short at 14.6 V: 21.3 W x 0.6 s = 12.8 J, two = 25.6 J -->
A failed close does no harm. The resistor takes at most about 26 J for two tries, and its maker allows 250 J. Wait a minute before you try again.

**What the firmware does by itself, so that you know who acts**

| Something happens | The pack does | You do |
|---|---|---|
| A pair over 3.60 V for 1 s while charging | stops the charge, counts as full | write it down |
| A pair over 3.64 V for 0.25 s | the cell-monitor chip stops the charge | write it down |
| A pair at 3.65 V for 2 s | opens the contactor, fault 25 | **pull the wall cord** |
| A pair under 2.90 V for 5 s | opens the contactor, no fault | charge it |
| A pair under 2.78 V for 2 s | the chip trips, fault 16; closes again only once every pair is at 3.00 V | charge it as in 14.9 |
| Charge current over 25 A for 2 s | stops the charge until the next restart | pull the wall cord |
| Current out over the step for 2 s: 40 A after every start, more only as you raise it in 13.11 <!-- src: PC_STEP_MS 2000 --> | opens the contactor, no fault | find the load |
| Cells over 60 °C or board over 70 °C, 2 s | opens the contactor, fault 24 | let it cool, find out why |
| Cells under 2 °C or over 50 °C | doesn't charge; starts only from 4 to 48 °C | wait |
| Board over 45 °C while charging | pauses, goes on under 40 °C | nothing |

<!-- src: pack_core.h: PC_O1_MV 3600; PC_HV_MV 3650, PC_HV_MS 2000; PC_UV_MV 2900, PC_UV_MS 5000; PC_C2_MA 25000, PC_C2_MS 2000; PC_OVER_MS 1000; 157 A = 2 x 105 x 0.75, pc_burst_limit_a at soc -1, and main.c always passes soc_pct = -1; PC_HOT_CELL_DC 600, PC_HOT_BOARD_DC 700, PC_TEMP_MS 2000; PC_CHG_T_LO_DC 20, PC_CHG_T_HI_DC 500, PC_CHG_BAND_DC 20; PC_CHG_BOARD_DC 450, PC_CHG_RESUME_DC 400. BQ OTP: COV 3.64 V 250 ms, CUV 2.78 V 2 s -->

**It does not:** measure its insulation from the case. That alarm is off, because it was never calibrated. The page says "Insulation monitor not calibrated." <!-- src: pc_live.c imd calibrated false; imd_r0 pending --> So an earth fault on the battery side gives no warning.

**Check:** you can say, without looking, what one press does while the contactor is closed.

### 13.2 Board awake, lid on: read only
*bring-up 22 again, 24 · 30 min · live: inside the pack only; for a moment the SB175 during the self-test*

**Why:** the same numbers as in 12.5, now with the lid on. What changed since then is the lid, its wires, and every plug you touched.

1. Nothing in the SB175, nothing in the outlet, no wall cord.
2. Press the button short, once, and let go.
3. Join the Wi-Fi, open the page.

| Check | Limit | Reading |
|---|---|---|
| State | "testing itself", then "contactor open", within about a minute | `____` |
| Four pairs | each 3.00 to 3.60 V, and as in 12.5 within 10 mV | `____ / ____ / ____ / ____ V` |
| Temperatures | near room temperature, under 10 °C apart | `____ °C` |
| Fault | none | `____` |
| Both thermocouples | room temperature | `____ °C, ____ °C` |

4. **Wi-Fi with the lid closed.** Walk to where the pack will stand, and to where you'll sit. The page must load and stay connected for 10 min. ⚠️ There's no limit in numbers for the signal. <!-- src: bringup.md step 24 -->

**Check:** all lines inside, page alive after 10 min.
**If it's wrong:**
- A pair that was right in 12.5 is missing or off now: J1 moved when it was plugged the second time. Off, open as in 14.1, look.
- Wi-Fi drops: turn the pack, or move the phone. If it stays bad, the fallback is a bare 31 mm wire out through one grill hole. That's a job with the lid off. The pack works by its button without Wi-Fi, but **don't do the first charge without the page.**

### 13.3 First close with the lid on, no load
*bring-up 23 again · 15 min · live: the SB175, about 13 V*

**Before you press:** the yellow "40 A MAX" hangs at the SB175 (12.27). No label: print and stick it first.

**Second person:** in the room.

1. One short press. Expect one clack.
2. Meter on the SB175: pack voltage. `reading ____ V`
3. Page: "nothing running", current under 2 A. `reading ____ A`
4. Is the fan running? Hold a strip of tissue at the grill: air must be drawn **in at the back** and come out at the front. The inverter drives the fan. ⚠️ Without a load on the outlet it probably stands still: the inverter's manual says the fan stops in saving mode. That isn't a fault. Write down what you see: `____`. <!-- src: fan on NTS-400P CN100 (C09 sheet); README 10: air blows into the box; CN100 power behaviour unread, README open item -->
5. Leave it closed for 10 min. Then press once. It opens.
6. Close and open it three more times, a minute apart. Same sound each time.

**Check:** four closes, four opens, no fault. After the last open the SB175 falls to under 1 V, in up to about 20 min ⚠️. `after ____ min`
**If it's wrong:** 14.9.
**Stop if:** the contactor stays closed after a press. Pull nothing. Hold the button 10 s. If it's still closed, go to 14.11.

### 13.4 12 V outlet with a small load
*own step · 30 min · live: the SB175 and your load's leads*

**Why:** the first current that you choose yourself, and it's small.

**Have ready:** a 12 V load of 1 to 5 A with its own switch and a fuse in its lead, for example a 12 V car bulb, and an SB175 plug for it. ⚠️ No such load or plug is in an order.

1. Contactor open, the load's switch **off**. Plug it in, plus to plus.
2. Press once, wait for the clack, then switch the load on. Always in this order: a load that's already on makes the precharge fail, with fault 9 or 21 (13.1). <!-- src: PC_PRE_TIMEOUT_MS 600; R911 10 ohm -->
3. Compare the page's current with your meter in the load's lead. `page ____ A, meter ____ A`. **Out must be positive.**
4. Run it for 15 min. Feel the SB175's housing.

**Stop if:** smell, a hot plug, or a press that does nothing. Load off at its own switch first, then the button.

**Check:** page and meter agree within 0.5 A ⚠️ my limit; discharge shows as "out".
**If it's wrong:** the page shows it as charging: the shunt's sign is the wrong way round in the build. **Don't charge the pack.** The overcharge and overcurrent limits look at that sign. It's a build setting and needs the USB cable, lid off, section 7.

### 13.5 Gate: does this firmware switch the inverter on?
*own gate · 20 min · live: 120 V AC at the outlet if the inverter runs*

The firmware switches the inverter on once the contactor has closed, and off before it opens. ⚠️ That line is new (24 December) and has only run on a computer. <!-- src: pack_core.c, inv_on when the state becomes PC_CLOSED; safety-hunt-2026-12.md --> If it fails, the outlet is dead although everything is healthy, and the fix is a firmware change, not a repair in the pack.

**Why it's a gate:** without the inverter, 13.6, 13.9 and the load test can't be done. The charge, 13.7 and 13.8, can.

| Check | How | Limit | Reading |
|---|---|---|---|
| Pack image is from after 24 December | ask before ops sends it, section 7 | yes | `____` |
| Outlet with the contactor open | meter on AC volts, both probes at once in the two slots | 0 V | `____ V` |
| Outlet with the contactor closed | the same | about 120 V | `____ V` |

One probe alone reads nothing, because of the shutters. Push both in together. Hold the probes by their guards. One hand if you can: clip-on probe holders are better.

**Any box outside its limit: stop, and skip 13.6 and 13.9** until the firmware is fixed. Until then don't trust the outlet to be dead either: the relay that switches the inverter keeps its last position without power, and it may have been flipped in shipping. <!-- src: bringup.c comment: relay may arrive flipped; latching K1101 -->

### 13.6 Inverter: first without load, then a lamp
*own step · 45 min · live: **120 V AC** at the outlet, C16 and the inverter's plug strip; 13 V at the SB175*

**Second person:** in the room, because this is mains voltage. If someone is stuck to it: button first, then help. If the button does nothing, push them off with dry wood.

**Have ready:** a lamp of 25 to 60 W with a plug; a plug-in GFCI adaptor if the bench check in section 8 found neutral joined to earth. ⚠️ No lamp is in an order.

1. Contactor open. Outlet empty. Close.
2. Listen: the inverter's hum or its fan. Smell for a minute at the front grill.
3. Outlet, AC volts, both probes together: about 120 V. In saving mode the reading may jump about without a load. Then read it again with the lamp on. `____ V`
4. Each slot against the earth hole. This inverter floats: expect about 60 V each, as in 8.3. `____ V, ____ V` **Repeat this line every time the lid has been open:** the wall's GFCI doesn't watch this side, and nothing else would show a wire on the case. <!-- src: README 0a: L to FG and N to FG both near 60 V means floating -->
5. Page: current with the inverter running and no load. `____ A`. This is the pack's own draw.
6. Open the contactor. The outlet falls to 0 V.
7. Plug the lamp in, its switch off. Close, then switch the lamp on.
8. Run it for 20 min. Page: current out about lamp watts divided by 12, plus the own draw. `____ A`
9. Read probe 2, on the inverter's case, every 5 min: `____ / ____ / ____ / ____ °C`

The inverter has a saving mode, and it's switched on. It sends short pulses until it notices a load. It needs a load of about 10 to 15 W to wake up. A small LED lamp may blink or stay dark. If you can see the inverter's light through the grill: green is running, orange is saving mode or switched off by the remote, red is a fault. <!-- src: section 8.3: NTS-400P manual, SW4 on, LEDs -->

**Check:** lamp steady, no smell, probe 2 rises slowly.
**If it's wrong:**
- Outlet dead, no fault: 13.5.
- The pack opened itself with fault 23, or shows 22: **before you clear it or press again**, unplug the load and check the 50 A inverter fuse, 14.3. <!-- src: pc_live.c advice text -->
- One slot reads near 0 V to earth and the other 120 V. **If 8.3 showed about 60 V each, a wire now touches the case: open the contactor, use nothing on the outlet, back to 12.16 and 12.18.** A GFCI adaptor would only hide it. If 8.3 already showed this, neutral is joined to earth inside the inverter: use the GFCI adaptor, and press its TEST with the lamp on. In saving mode the adaptor may drop out by itself ⚠️ not tried.

**Stop if:** a tingle from the case or the lamp. Let go, then the button. If it does nothing, don't touch the lamp or the case again: go to 14.11. Afterwards back to the tests in 12.17 and 12.18.

### 13.7 First time in the wall
*README 19 · 30 min · live: **120 V AC** at the inlet, C15 and the charger, as long as the cord is in, whatever the pack does*

**Second person:** in the room.

**Why it's its own step:** no switch in the pack turns this off. Only the cord does. <!-- src: README "To take the lid off later" -->

**Have ready:** the wall cord (from 12.18), a wall outlet you can reach fast, on a circuit whose breaker you know. **It must be a GFCI outlet**, or have the GFCI adaptor in it: 3.6. No GFCI, no wall.

**Before the cord goes in**

| Check | How | Limit | Reading |
|---|---|---|---|
| Gate 12.24 | all boxes | inside | `done ____` |
| Charger relay and mains sense on the bench | 7.33 | passed | `done ____` |
| Current sign | 13.4: out was positive | yes | `____` |
| All temperature sensors | page | each near room temperature, none stuck or missing | `____ °C` |
| Four pairs, page against meter | 12.5 | within 10 mV; today on the page as then | `____` |
| Charger's setting and polarity | record of sections 8 and 9 | 14.2 V, 2-stage; red in V+, black in V− | `____` |

<!-- src: firmware answers 24 Dec item 4, "before the first charge" -->

**Any box outside its limit: stop, and don't plug in.** The polarity matters because this charger, turned round on a battery, blows a fuse inside itself. <!-- src: NPB-360-SPEC: reverse polarity, by internal fuse open -->

1. SB175 empty. Outlet empty. Contactor open, board awake, page open. At the GFCI outlet: press TEST, it clicks off; press RESET. Then AC volts from its narrow slot to its earth hole: about 120 V. `____ V` Not 120 V: it has no earth, use another outlet.
2. Cord into the pack's **inlet** first. Then hands off the case.
3. Push the plug into the wall. Stand to the side. Listen for 10 s, hand near the plug.
4. Page: "AC present" or a charge that waits. **This is the last polarity check:** the board reads mains on the charger's plus wire. A charger with its wires swapped shows no mains. Then don't close: cord out. <!-- src: pin-check-AH section 4: C10 and C12 swapped, the sense wire reads no charger --> The charge **doesn't** start by itself with the contactor open. <!-- src: README 19: plugging in alone does nothing -->
5. AC volts from a lid screw's head to the earth of another wall outlet: under 1 V. `____ V` ⚠️ my limit.
6. Smell at the rear and front grill for 2 min.
7. Now close: one short press. Within a few seconds the charger relay clicks, softer than the contactor.
8. Page: charging, about 20 A. `____ A`

**Check:** current **in**, 15 to 22 A ⚠️ my window round the charger's 20 A; all four pairs rise by a few hundredths of a volt at once and by about the same.
**If it's wrong:**
- Breaker or GFCI trips: cord out of the wall. Don't try again. Back to 12.17 and 12.18.
- Relay clicks but no current: the charger's switch or its 30 A fuse. The firmware gives up after 60 s and tries again 10 min later. <!-- src: PC_DEAD_MS 60000, PC_DEAD_HOLD_MS 600000 -->
- No click: a cell is outside 4 to 48 °C, a pair is already at 3.55 V, or the board doesn't see mains. <!-- src: PC_CHG_START_MV 3550 -->
- Current shows as **out**: button, cord out. The shunt's sign, 13.4.

**Stop if:** smell, crackle, a tingle, or smoke. **Plug out of the wall first**, then the button.

### 13.8 First full charge
*README 19 · 90 min hands-on over a wait of about 7 h, 8 h at most · live: 120 V AC inside; 13 to 14.2 V at the SB175*

**Second person:** in the room for the first hour and for the last one, when the pairs climb. In the house in between.

**Why so careful:** these cells have never been full in this pack. The smallest pair reaches the top first, and nobody knows which one that is.

It goes straight on from 13.7. Start time: `____`

**The first 30 minutes: stay beside it.** Every 5 min read probe 1, the push-on at the charger relay.

| Minute | 0 | 5 | 10 | 15 | 20 | 25 | 30 |
|---|---|---|---|---|---|---|---|
| Probe 1, °C | | | | | | | |
| Current, A | | | | | | | |

**Pull the wall cord if** probe 1 goes above 70 °C, or if it's still climbing after 30 min. ⚠️ 70 °C is our own limit. The makers give no current rating for these push-ons. <!-- src: README 19 --> It counts as still climbing if the last three readings each rose by more than 1 °C. ⚠️ My rule.

**After that: every 15 min, in the same room or the next one.** Never leave the house, never sleep. Latest end, 8 h after the start: `____`

| Time | Pair 1, V | Pair 2, V | Pair 3, V | Pair 4, V | Current, A | Warmest cell, °C | Probe 1, °C |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |

Print more lines: 7 h makes 28.

**What each reading should do**

| Part of the charge | Pair voltages | Current | What to do |
|---|---|---|---|
| First minutes | jump up by a few hundredths of a volt | rises to about 20 A | stay |
| Hours 1 to 6 | nearly flat, creeping up, all four within about 20 mV ⚠️ typical, not a limit | steady, about 20 A | read every 15 min |
| Last hour | begin to climb faster, one pair ahead of the others | still about 20 A | **stay beside it, read every 2 min from 3.45 V** |
| Balancing | from 3.40 V, a pair 15 mV above the lowest gets bled with about 50 mA, but only while the current is under 5 A | | nothing to see |
| End, by the pack's own rule | together at 14.1 V or more | under 5 A for 60 s | it stops: full |
| End, the likely one the first time | one pair at 3.60 V for 1 s | still high | it stops: counts as full too |

<!-- src: PC_FULL_STACK_MV 14100, PC_FULL_MA 5000, PC_FULL_MS 60000; PC_O1_MV 3600; balancing.md: from 3.40 V, start 15 mV, stop 5 mV, about 50 mA, |I| up to 5 A. About 7 h for two thirds at 20 A: README 19 -->

1. Write down **which pair gets to the top first**: pair `____`. It's the smallest. <!-- src: README 19 -->
2. Write down all four voltages at the moment it stops: `____ / ____ / ____ / ____ V`, time `____`.
3. It stopped because (page): `____`.
4. **Only this first time,** leave the cord in for 30 min more and watch: current 0 A, `____ A`, and the pairs sink back. That proves the relay really opened. Pairs that stay at 3.55 V, or any current in: the relay sticks. Cord out, and don't charge again. It doesn't start again before the pack is under 13.3 V. <!-- src: PC_RESTART_MV 13300 -->
5. **Plug out of the wall. From the next charge on, do it as soon as it's full.** Then out of the inlet.
6. **How fast was the charger cut off?** On the page, Analysis, in the text that begins "Since it was built": a sentence that begins "Charger relay, last switched off above 2 A". Copy all of it: `____`. <!-- bench-checks.md 35 (c); firmware 2212, 2215 (9fe8db76) -->
   - "Released" after at most **40 ms** and "2 A or less" after at most **100 ms**: good. <!-- bench-checks.md 35 (c), limits of 29 Dec; pcb 2821 -->
   - Longer than that, either one: tell the firmware agent, who then adjusts a limit. You may go on charging.
   - "Not seen released within 1 s" or "still above 2 A after 1 s": the relay may stick. Don't charge again before the firmware agent has seen it.
   - No such sentence: the current was already under 2 A at the end. That isn't a fault. Look again after the next charge.
   - ⚠️ Tested on a computer only. Never open the lid or plug in USB for this.

**What ends the charge, and what doesn't**

- **The charger never does.** In its 2-stage setting it holds 14.2 V, 3.55 V per cell, as long as the cord is in. <!-- src: NPB-360-SPEC 2 stage curve; setting README 0a -->
- **The pack does:** the board opens the charger relay by the two rules in the table above. After that no current reaches the cells, although the charger is still on.
- **If the relay sticks and more than 2 A still flows:** fault 7, the contactor opens and cuts the charger off. <!-- src: selftest.c E_RLY, current with the relay off -->
- **If the relay sticks and less than 2 A flows:** nothing notices. The cells are then held at 3.55 V until you pull the cord. ⚠️
- **If one pair climbs further:** at 3.65 V for 2 s the contactor opens, fault 25.

**What the cells' maker says:** charge to 3.65 V at most, end the charge when the current has fallen to 0.05C, which is 10.5 A for a pair. Set a time limit, and end any charge after **8 h**. It says nothing for or against holding 3.55 V. <!-- src: EVE LF105 rev E: table 8 (max 3.65 V); 0.05C cut-off in section 3; 4.3.2 "Long Charging Time Protection" 8 h; 5.4 reasonable charging time limit; 0.05 x 105 x 2 = 10.5 A -->

**The pack stops after 8 h by itself.** ⚠️ Tested on a computer only, so this first time you are the time limit too: 8 h after the start, cord out, full or not. The page then says "8 h of charging without getting full: stopped. Find out why, then press Charge again on the page".
- From empty, 210 Ah at 20 A takes over 10 h. An empty pack always needs two goes, and that is a good reason. <!-- calc: 210/20 = 10.5 h -->
- **To go on:** next day, Pack control, "Charge again", then "Yes, charge again". That allows up to 8 h more. <!-- src: firmware 2181; pack_core.h PC_CHG_MAX_MS, PC_TXT_HOURS -->
- **The 8 h add up over several charges.** Pulling the cord doesn't set them back. Only a full charge by the first rule does, or "Charge again". After a stop on one pair the clock runs on, so the next charge may stop early. That isn't a fault. Look at the pairs before you press "Charge again": it's fine if one pair stands higher and the gap at the end shrinks from charge to charge. Gap at the end, highest less lowest: `____ / ____ / ____ mV`. **It doesn't shrink: stop, and find out why.** <!-- firmware 2185 --> The page shows the hours so far. <!-- src: pack_core.c: chg_ms = 0 only at full_stops++; dashboard hours() -->
- **No good reason:** a load that runs all the time, a weak charger, or a bad cell. Find it first.

If it stopped on one pair and the other three were far behind, the pack is unbalanced. That isn't dangerous. But it doesn't fix itself fast: 1 % of a pair takes about 42 h of bleeding, and it only happens near full. <!-- src: balancing.md: 2.1 Ah at 50 mA = 42 h -->

**Check:** all four under 3.65 V throughout, no fault, warmest cell under 45 °C ⚠️ my limit (the pack stops charging at 50 °C). The display now shows a charge when you press. But only if it stopped by the first rule, all together at 14.1 V. **A stop on one pair at 3.60 V doesn't count:** the page still says "charge not known yet" and the display stays black. That is likely the first time, and it isn't a fault. <!-- src: pc_soc.c: only full_stops anchors; pack_core.c O1 path sets chg_full without full_stops++ -->

**Pull the plug from the wall at once if**
- a pair passes **3.65 V**. The pack should have stopped at 3.60 V, so something isn't working,
- probe 1 passes 70 °C,
- anything smells, or is too hot to keep a hand on,
- the page stops answering for more than 2 min and you can't see the pairs any more,
- 8 h have passed since the start, or
- you have to leave.

### 13.9 First discharge: 400 W for an hour
*README 20 · 110 min · live: 120 V AC at the outlet and your load, about 13 V at the SB175*

**Second person:** in the room, because every joint carries its full current for the first time.

**Why:** the inverter's maker asks for 15 cm of free space at both of its ends. The pack gives about 40 mm at one end and about 20 mm at the other. This test decides whether that's good enough. <!-- src: README 20 --> 400 W makes about 35 to 40 A, which every joint in the pack sees at the same time.

**Have ready:** a load of about 400 W that you can switch on in steps of 100, 200 and 400 W: for example four 100 W filament or halogen bulbs, **each with its own switch**. No dimmer, no LED bulbs, no motor, no electronics (not ordered yet).

**Before:** 13.5 and 13.6 done, and at least half full. Straight after 13.8 it is, even if the page doesn't know the charge. Lid on, fan running, room at a normal temperature, wall cord **out**. <!-- src: README 20: lid on, from 50 % or more -->

1. Contactor closed, load plugged in, its switch off. Read everything once: line 0.
2. **First 100 W for 5 min, then 200 W for 5 min.** Each time add up the four pairs and take away the page's voltage, with its sign. The page does it for you and catches every peak: "Cells added against pack reading: largest gap since closing … mV". Write that number down after each step. <!-- src: dashboard gap(); firmware 2181 --> It counts from the last close, so it only ever grows. Check it once by hand, with no load. The load should add about 0.07 to 0.16 V at 400 W ⚠️ (estimate, not measured). <!-- firmware 2158: 35 to 40 A x 2 to 4 mohm; round 6 -->

   | Load | Pairs added up minus the page's voltage, V |
   |---|---|
   | None | ____ |
   | 100 W | ____ |
   | 200 W | ____ |

   Estimate for 400 W: gap with no load + 2 × (gap at 200 W − gap with no load): `____ V`. **Over 0.5 V, plus or minus: don't go to 400 W.** Load off, and tell the firmware agent. <!-- src: bench-checks.md 34 (b) -->
3. All 400 W on. Minute 0 is now. Every 5 min one line. **Current over 38 A: switch one bulb off.** Over 40 A for 2 s the pack opens by itself, and you don't raise the step before 13.11. <!-- src: PC_STEP_MIN_A 40; calc: 400 W / 0.88 / 13 V = 35 A, 38.5 A at 11.8 V -->

| Minute | Inverter case, probe 2, °C | Box air or board, page, °C | Warmest cell, °C | Pair 1, V | Pair 2, V | Pair 3, V | Pair 4, V | Current, A |
|---|---|---|---|---|---|---|---|---|
| 0 | | | | | | | | |
| 5 | | | | | | | | |
| 10 | | | | | | | | |
| 15 | | | | | | | | |
| 20 | | | | | | | | |
| 25 | | | | | | | | |
| 30 | | | | | | | | |
| 35 | | | | | | | | |
| 40 | | | | | | | | |
| 45 | | | | | | | | |
| 50 | | | | | | | | |
| 55 | | | | | | | | |
| 60 | | | | | | | | |

4. Feel the lid, the SB175 and the wall round it at 15, 30 and 60 min. Warm is fine.
   At minutes 0, 10, 30 and 60 read the largest gap again: `____ / ____ / ____ / ____ V`. At most 0.5 V, either way. **Over 0.5 V, or the pack opens with fault 17: load off, stop, and tell the firmware agent.** It opens by itself after 1 s over 0.6 V. The inverter's ripple could push the two readings apart; nobody has measured it.  <!-- src: bench-checks.md 34 (b), pcb 2155; bringup-fw.md item 13; pack_core.h PC_SUM_MS 1000; firmware 2153 -->
5. After 60 min: load off, wait 5 min, contactor open.
6. Note how far each pair fell below the others under load. The one that falls most is the weakest pair or the worst joint: pair `____`, `____ mV`.

**Pass:** the inverter didn't switch off, showed no fault light, and probe 2 levels off, which means the last three readings differ by less than 1 °C. ⚠️ The 1 °C is mine.
**If it's wrong:** the inverter switches off by itself: write the minute and the temperature: `____ min, ____ °C`. It has its own over-temperature switch, and it isn't damaged. The pack's inverter is then good for about 250 W continuous, not 400 W. <!-- src: README 20 --> The maker gives 240 W without any forced air. <!-- src: docs/cooling.md: 240 W natural convection -->
**Stop if:** (load off at its own switch first, then the button) smell; the page is gone for 2 min; probe 2 still climbing fast at 60 min; a pair falls under 2.95 V; a cell reads over 50 °C. ⚠️ The last one is my limit. The pack opens by itself at 2.90 V and 60 °C.

### 13.10 Second tightening
*README 20 · 120 min, cold, and at least 24 h after 12.21 · live: pack bars, main fuse, strap, in-bar, B+ ring, cell bars, J1*

**Why:** copper, tin and coating settle under a nut after the first heat. A nut that's a little loose gets hot, and then looser. **What requires the wait:** our own rule. No maker of these parts asks for it. ⚠️ <!-- src: README 20 -->

**Second person:** in the room. Strap and fuse stay live. They also hold the lid.

**Tools:** torque wrench, taped deep sockets 13 mm and 10 mm, Kapton, permanent marker.

1. Open the pack as in 14.1, lines 1 to 9. **Leave the strap in and J1 in**, because you only tighten.
2. One nut at a time. Uncover it, tighten it, look at its stripe, cover it with new Kapton, then the next.
3. **Only tighten. Never loosen.** If a nut must come off: J1 out first.

| Nut | Torque | Turned? Stripe moved by |
|---|---|---|
| 2151, stud next to the SB175 (50 A) | **7.5 N·m** | `____ °` |
| 2151, stud next to the contactor (30 A) | **7.5 N·m** | `____ °` |
| 5191 stud, top of the strap | **7.5 N·m** | `____ °` |
| Strap foot | **8 N·m** | `____ °` |
| Node A, black ring | **8 N·m** | `____ °` |
| Node B, by the DC outlet's minus | **8 N·m** | `____ °` |

<!-- src: README 20; docs/torque.md: Blue Sea 7.5 (max 8.47), M8 nodes 8, foot 8 -->

4. Before you touch the 2151: SB175 under 1 V. The inverter's capacitors can hold it up for 20 min. Clip a 1 kΩ resistor across it for 30 s, then measure.
5. Four probes for 13.11, insulated tips, Kapton over each: probe 1 on the strap beside the main fuse's nut; probe 2 on the strap's foot, close to its nut; probe 3 on the contactor's in-bar, as close to the contactor's stud as you can reach; probe 4 on the plastic of the main fuse block.
6. Close as in 14.2, but strap and J1 weren't out, so start at its line 6.

The contactor's and the SB175's own nuts are under the plate. You can't reach them here. They had their second tightening in section 9.

**Check:** six stripes, six numbers. No nut turned more than about 30°. ⚠️ My limit.
**If it's wrong:** a nut turns a long way or never gets tight: its thread or its spring washer. Don't use the pack. J1 out, strap out, nut off, look.
A black or purple spot on copper, or brown Kapton: that joint got hot. J1 out, strap out, clean it, fit it again, and repeat 13.9 with the probe on it.

### 13.11 Temperature run: from 40 A up to 175 A
*README 20 · 240 min for four steps, plus the charges between them · live: the SB175 and the load's cable*

**Until this has passed: 40 A at most.** After it, the pack may run for long at the highest step that passed, and no higher.

**Why:** 13.9 put only about 40 A through the pack. Heat in a joint grows with the square of the current: 80 A makes four times as much, 175 A about nineteen times. The temperatures below 175 A come from a calculation with guessed joint resistances. Only this run shows the real ones. <!-- src: README 20: only about 40 A; docs/power-train.md "Heat in the main fuse path over time" -->

**Second person:** in the room.

**Have ready:** a plain resistive load **with its own switch,** a cable and an SB175 plug sized for the step; a thermometer that reads four probes up to 150 °C. ⚠️ Neither is in an order: 175 A at 13 V is a load of about 2.3 kW.

**Before each step:** the pack full and cooled down to the room, lid on, wall cord out, **nothing on the 120 V outlet**. The fan then probably stands still. That is how the DC outlet is used, so that is how it's tested. One step empties up to 60 % of the pack, so plan one step per charge above 80 A. Room: `____ °C`

1. Contactor open. Load connected, its switch off. Close.
2. Load on at **80 A**. Every 5 min one line, and smell at the grill. Go on until the last three readings of every probe differ by less than 1 °C, 30 min at least.
3. Load off. Full again and cold: the same at **120 A**, then **150 A**, then **175 A**, that one for 54 min at most. Go up only if the step before passed.

| Step, A | Minute | 1: strap at the fuse, °C | 2: strap foot, °C | 3: in-bar at the contactor, °C | 4: fuse block plastic, °C | Warmest cell, °C |
|---|---|---|---|---|---|---|
| | 0 | | | | | |
| | 5 | | | | | |
| | 10 | | | | | |
| | 15 | | | | | |
| | 20 | | | | | |
| | 25 | | | | | |
| | 30 | | | | | |

What the calculation expects at the end of a full discharge, room at 25 °C. ⚠️ Not measured; the joints alone can move it by about 20 °C either way. <!-- src: docs/power-train.md; cad/analysis/heat_path/nofan.py -->

| Step | Probes 1 to 3, fan standing still | Probes 1 to 3, fan running |
|---|---|---|
| 120 A | 64 to 68 °C | lower |
| 150 A | 84 to 89 °C | lower |
| 175 A | **106 to 112 °C: over the stop** | 87 °C |

So expect to stop during the 175 A step if the fan stands still. That isn't a mistake of yours. The pack's limit is then the step below.

**Stop temperatures. Load off at its own switch first, then the button:**

| Where | Stop at | Why |
|---|---|---|
| Probes 1, 2, 3 | **100 °C** | the lowest rating near these joints is 105 °C (SB175 housing, PVC wire) <!-- src: docs/power-train.md --> |
| Probe 4, fuse block | **85 °C** | ⚠️ our own guess: Blue Sea gives no limit for this plastic |
| Warmest cell | **50 °C** | ⚠️ our own; the pack opens by itself at 60 °C |
| Probe 2 against probe 3 | **30 °C apart** | ⚠️ our own: one of the two joints is bad <!-- src: README 20 --> |

Also stop if the page is gone for 2 min, or if anything smells.

**Pass:** every probe levels off below its stop temperature. Highest step passed: `____ A`. Only now take the yellow "40 A MAX" off, and stick the white label with this number, the date and the hottest room beside the SB175.
**Hot rooms:** the joints get hotter by as much as the room does. Hottest room for this current is your room plus 100 minus the hottest of probes 1 to 3: `____ °C`.
**If it's wrong:** the hottest joint is the bad one: J1 out, strap out, both faces clean, Ox-Gard at the foot only, foot **8 N·m** and stud nut **7.5 N·m** again. Then the same step once more.

**The program limits this too.** It allows 40 A after every start of the board. Over the step for 2 s, the contactor opens, even under load. <!-- src: pack_core.h PC_STEP_MIN_A 40, PC_STEP_MS 2000; firmware 2181 --> ⚠️ Tested on a computer only.

**How to raise it, before each step here:**
1. Contactor open, page open, Pack control. It says "Current step: 40 A".
2. Press "Raise to 80 A". The page asks "Raise the current step?". Press "Yes, raise it".
3. For a higher step, do the same again: 120, then 150, then 175. It goes up one step at a time.
4. Read the limit the page now shows: `____ A`. If it is lower than the step, the page says why.
5. "Back to 40 A" takes it down again, also with the contactor open.

**For 175 A the page wants three more things:** your 150 A run has passed, every cell is at 0 °C or more, and the charge is known and at least 20 %. <!-- src: pc_webctl.c WC_R_TOP; dashboard dialog up -->
- **Known means one full charge since the board was last switched on.** The charge must have ended by the first rule in 13.8, all together at 14.1 V. A stop on one pair doesn't count, so the pairs must first be balanced enough to reach 14.1 V. That can take several charges. <!-- src: pc_soc.c anchor full_stops; pc_webctl.c "one full charge since the pack was switched on" -->
- **So the board has to stay on while the pack cools down.** With the contactor open it switches off after 10 min, unless the page is open. Leave the page open on a computer that doesn't go to sleep. ⚠️ Never tried on a board. Look after 15 min whether the page still shows the charge: `____ %`. The firmware agent will make the board remember the charge when it switches off, before this step. <!-- src: pc_idle.h: web counts as use only with the contactor open; open_limit 10 min -->
- Below 20 % the limit falls and the contactor opens under load. Start full and **switch the load off after 54 min at the latest** (about 25 % left). That is long enough: the calculated joint temperatures are then within 1 °C of a full discharge. The cells are about 5 °C short of it. <!-- src: 210 Ah x 0.75 / 175 A = 54 min; cad/analysis/heat_path/run175.py: 110.8 against 111.7 °C, cells 44 against 49; EVE PBRI-LF105-D06-01 version E table 12, p. 22: 1C = 210 A for the pair from 0 to 60 °C at 20 % charge or more -->

**Nothing above 175 A, not even for seconds.** The program opens. <!-- src: PC_BURST_CAP_A 175 -->

**Afterwards, in normal use:** every start goes back to 40 A. For more, raise it on the page first, never above the number on the white label. The page would let you go higher; the label is the rule.

### 13.12 Settings that need the finished pack
*firmware bring-up notes · 30 min, after 1 h at rest · live: inside the pack only*

Two of the board's settings can only be measured in the finished pack. Neither changes what the pack does to protect itself.

| Setting | What it is | How | Now |
|---|---|---|---|
| Temperature offset | the board's sensors against real air | pack at rest 1 h or more, lid on; a thermometer in the box air near the board; offset is air minus reading, at most 15 °C either way | `air ____ °C, page ____ °C` |
| Insulation monitor zero | the reading of a healthy pack, so that a bad one shows | healthy pack, earth lead on the board, wall cord and USB out; the value should be within 0.02 of 0.3125. Then two test faults through 2.2 MΩ must both raise the alarm. The firmware can't store the value or raise the alarm yet | not possible yet: **the pack has no insulation alarm** |

<!-- src: fw/spec/bringup-fw.md: ntc_off, imd_r0; bringup.md step 25 -->

1. Write down the two temperatures. That's all you can do today.
2. ⚠️ Storing the offset needs the bring-up firmware and the USB cable, so the lid is off, while the measurement needs the lid on. Do it the next time the lid is off anyway.

**Check:** both numbers on the record sheet.
**If it's wrong:** more than 15 °C apart: that isn't an offset, it's a broken sensor or a warm board. Measure again after a night off.

### 13.13 What to write down for good
*own list · 15 min · live: nothing outside*

- Pair that reached the top first, and all four voltages at the stop.
- Pair that sagged most at 400 W.
- Probe 1 after 30 min, and probe 2 after 60 min.
- Every nut that turned in 13.10.
- The J1 tally. Limit 20.
- Every fault number, with the date, and what you were doing.
- Energy out from full, from the page's energy record, the first time you use the pack down to 20 %.

**Check:** the sheet is filled in and photographed.

### What this pack has never been tested for

Say this to anyone who asks, and don't use the pack as if it weren't true.

- The firmware has never run in a pack. Its limits come from data sheets and simulation.
- 175 A continuous: designed for and calculated, never run, until 13.11 has passed. A 300 A burst: the first pack program doesn't allow it. Later, likely but not guaranteed by the main fuse, which could open early. <!-- src: docs/power-train.md; MB-21 -->
- A real short circuit. The contactor may weld before the fuse has cleared it, and close to the main fuse the current may be more than the fuse can break. <!-- src: docs/fuses.md section 7; README GV141 note -->
- 60 °C, frost, rain, dust, vibration in a car. It isn't waterproof: the grills are open.
- A drop. The design holds 5 g, about a hard set-down. <!-- src: README "A dropped pack is out of service" -->
- The insulation monitor. It gives no alarm at all.
- The charger relay's push-ons at 20 A for hours, until 13.8 is done.
- Mains safety as a certified product. The tests in section 12 are ours, and nobody has inspected the pack.
- Another battery or charger on the DC outlet. Don't.
