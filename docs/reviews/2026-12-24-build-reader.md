<!-- Fresh reader of the whole build text, 24 Dec 2026. MAJOR 1 to 10 and MINOR 1 to 11 were applied the same night (minor 11 stays as it is: the taped driver on live bars is stated openly in step 1). -->
# Build instructions, fresh read (24 Dec 2026)

## 1. Verdict
No BLOCKER found. The order of work can be built, but the text needs MAJOR 3 to 10 fixed before Chris follows it. No open finding changes a part, quantity or length in an order. MAJOR 1 and 2 were fixed while I was reading.

README = `versions/v17-option-d/README.md`. Line numbers are of the file as read at commit 7bb836d5.

## 2. Findings

### MAJOR

**1. FIXED while I was reading (commit 61e1266b). Green/yellow 18 AWG wire was 6 ft in the DigiKey record, 9 ft in the buy list.**
- Both now say 9 ft (`docs/orders-2026-12-24/digikey.md` line 73). My need is 1395 mm, or 1465 mm (4.8 ft) with +10 mm on each lead. 9 ft also covers remaking the longest lead (6.35 ft in all).
- The record says the live cart was read back at 9 ft. I did not open the cart.

**2. FIXED while I was reading (commit 61e1266b). The torque table showed 8 N·m in the "Use" column for the cell nuts.**
- `docs/torque.md` line 8 now reads: maximum 6 N·m, use 4.0 N·m, "never 8 N·m". Agrees with README 0c and 1.

**3. Kapton on the contactor's A1 nut can't be done at step 15. CONFIRMED (STLs).**
- Step 15: "Kapton over the strap's two nuts and the contactor's A1 nut as well". It is given as protection against a short above the fuse's 10 kA rating.
- `nut_ct_0` is at z 239.8 to 247.8, under the copper (`bus_mod_in` z 249.8 to 253.0) and under the bay plate (z 246.6 to 249.8). Deck 1's top is at z 221.6, so the nut hangs in a 25 mm gap. Step 5 itself says these nuts can't be reached in the pack.
- Fix: move the A1 nut's Kapton to step 5, after the 24 h retorque and before the bay goes in. Step 15 keeps only the strap's two nuts.

**4. Step 17 asks for a look at the GV14 stripes and the copper at T1/T2. They can't be seen. CONFIRMED (STLs).**
- Same geometry: stripes are on the nuts under the plate; the copper at T1/T2 is under the contactor body.
- The reader either skips it or believes he checked it.
- Fix: delete the sentence. The bench check at step 5 is the real one.

**5. Step 17 (k) can't be done where it stands. CONFIRMED.**
- (j) ends with the lid lowered. (k) then measures "lid stud thread to the front stud". Both threads are inside the closed box; outside, their heads are flush and powder coated.
- Fix: delete (k). Add "lid stud to front stud" to (h), where the lid is open and the chassis lead is already on.

**6. A correct outlet can fail tests 17 (g) and (i). CONFIRMED that it is tamper-resistant (maker's drawing); how the shutters react to one probe not tried on the part.**
- `docs/bom.md` P13, `docs/lid-parts.md` line 193 and `docs/harnesses.md` say the 738W-X2/35 is tamper-resistant. A single meter probe does not open the shutters, so the slots read open.
- A good outlet then fails (g). In (i), "outlet side ≥ 100 MΩ" passes because the tester touches nothing: a faulty joint would also pass.
- Fix, no new part: push the bought wall cord's plug into the outlet and measure at the cord's C13 end. Check the cord's own wiring first.

**7. The flex tail's Kapton is never put on. CONFIRMED.**
- Step 11 says the end is "still taped over with Kapton"; bring-up step 22 relies on it. No earlier step tapes it.
- From the first sense screw in step 1 the tail's fingers are live, up to about 13 V across the row. The tail is then handled at 1b and 2 and stands against the metal rear plate.
- Fix: in step 1, before the first sense screw: "Kapton over the tail's bare fingers, both faces; it stays on until 15-J1".

**8. The series-bar positions are missing from the steps that need them. CONFIRMED.**
- Step 0c says only "bus_A, bus_B, bus_A". That the second bus_A is turned end for end, that bus_B's tap points to −y, and that bus_B must be marked on opening the parcel, stands under "Renders" at the end.
- Step 00 handles all three look-alike bars first. A mix-up puts a tap 0.36 or 0.71 mm off; the flex ring is a 3.4 mm hole on an M3 screw, about 0.2 mm of room each way. It shows only in step 1, after the 24 h retorque, on a live module.
- Fix: move that note to step 00 (mark B) and step 0c (which way round).

**9. Step 10 does not say which way the fan blows. CONFIRMED.**
- `docs/cooling.md` line 56: "blowing in". README step 10 says only "held against the rear wall".
- Fix: "air blows into the box; arrow or label side checked with 12 V before the screws go in".

**10. First charge and first hot run are in no build step. CONFIRMED.**
- Sheet C10 asks for a heat check of the relay push-ons after 30 min at 20 A; the maker gives no current rating.
- `docs/cells.md` section 7 replaces cell testing with "the first full charge" and step 17b, with pair voltages logged. Step 17b has only the inverter run.
- `docs/torque.md` asks for a retorque of every copper joint at 24 h and after the first hot run, and for a 175 A, 30 min test of the strap foot with an IR camera. README has no retorque for node A, node B, the 2151, 5191 and strap nuts. No list has a 175 A load or an IR camera.
- Fix: one step "First charge" after 17: charge, log pair voltages, cord out, lid off by the service steps, feel the push-ons, retorque the reachable nuts. Drop the 175 A test or say when it happens.

### MINOR

1. **Bring-up cables, step 0a.** It lists C02, C04, C05. Bring-up step 6 says "press the button", and the button is the only way to wake the board: add C07. CONFIRMED.
2. **The main fuse makes a bare live stud from step 8 to step 15.** Fuse 250 A goes on at step 8; the 5191 stud (z up to 297.5) is then pack + while deck 2 and all leads go in. The checks show the fuse lifts out freely with the strap off. Fix: fit this fuse at step 15. CONFIRMED order, PLAUSIBLE hazard.
3. **C02's loose B+ ring.** C02 enters at step 7 with the GND ring; its B+ ring hangs bare until step 15. Fix: Kapton on it at step 7. CONFIRMED.
4. **Torque missing where the nut is tightened.** Steps 8 (5191 M10, 8.47 N·m), 12a and 13 (2151 studs, 7.5), 15 (foot 8, top 7.5). Step 17 (j) says "same torque" as step 15, which gives none. Step 5 lists the strap foot's 8 N·m as if the strap went on at the bench. CONFIRMED.
5. **Lid screws missing from "To take the lid off".** The six M3 screws are never taken out; the text goes from the antenna to lifting the lid. CONFIRMED.
6. **Step 17 opens with "hold the button 10 s, unplug J8".** 15-P has already done both, so the button is unplugged. Fix: "check that J8 is unplugged and the board is off". CONFIRMED.
7. **Two reaches for one button lead.** (j): it "reaches only" about 100 mm up. Lid removal: lift about 150 mm, then unplug J8. My straight spans are 95 and 139 mm against a 300 mm lead, so both look reachable unless the ties hold it. Fix: one number, 100 mm. PLAUSIBLE.
8. **Flex sense screws have no 24 h retorque** in README; `docs/torque.md` line 9 asks for one. Deck 1 covers them from step 2. CONFIRMED.
9. **Closing after service** says "as in (j)" but leaves out the antenna jack and its insulation reading (jack to lid open). CONFIRMED.
10. **Order of reading.** Step 17b stands after 18; 17 (e) is done after (i); (d2) is done after (j); step 0c needs work from steps 1, 2 and 5. Step 2 has an unopened bracket at "until step 9a)". Fix: print the parts in the order they are done. CONFIRMED.
11. **Driver used on live bars.** `other-shops.md` quotes the driver's manual: not for live parts. Step 1 uses it on live bars, taped. The text handles this openly; Chris should know it goes against the manual. CONFIRMED (repo's quote; manual not opened).

## 3. What I checked

| Item | My number or reading | Requirement, source | Result |
|---|---|---|---|
| J1 and Z-strap, first fitting | strap at 15, J1 after it | J1 out whenever the strap goes on; bringup.md 22 | PASS |
| J1 and Z-strap, lid work | 17: strap out, J1 out; (j): strap on, then J1 | same | PASS |
| J1 and Z-strap, service | strap out, J1 out, J2 to J7; reverse on closing | same | PASS |
| J8 | after J1, contactor open, not pressed | bringup.md 22 | PASS, wording MINOR 6 |
| CN500 | Kapton before first close, off at (j), plugged with contactor open | 120 V on pins 4 and 6 when closed | PASS |
| Wall cord | first thing out at lid removal; first used after tests (g) to (i) | mains stays on inlet, C15, charger | PASS |
| Contactor nuts | z 239.8 to 247.8, plate bottom 246.6 | reachable at steps 15 and 17 | FAIL, MAJOR 3 and 4 |
| Earth test on closed lid | both threads inside | reachable | FAIL, MAJOR 5 |
| Outlet tests | shutters | correct outlet passes | FAIL, MAJOR 6 |
| LED plug at step 14 | plug z 303.9 to 318.0, enters from above | reachable with front plate on | PASS |
| Relay leads through deck 2 | deck 2 is cut away for x under −120, y over 43 | P1a with C05's plug passes | PASS |
| C01 shunt cable | in no order | Chris has it (decisions.md, 3 Dec) | PASS |
| Red and black 10 AWG | 7 ft and 5 ft in both lists | buy list | PASS |
| Green/yellow 18 AWG | 1395 mm | 9 ft in both lists now | PASS after the fix |
| Cell nut torque | README 4, table now 4.0 | EVE maximum 6 | PASS after the fix |
| Charger output reading with no battery (0a) | sheet has no line that I found either way | meter must read 14.2 V | NOT CHECKED: look when it is on the bench |
| Outlet type | note "TAMPER RESISTANT", panel 0.8 to 2.0 mm | Qualtek drawing 738W-X2/35, https://www.qualtekusa.com/images/AC_Receptacles/pdfs/738wx235.pdf | CONFIRMED |
| Live DigiKey cart | not opened | signed-in browser barred | NOT CHECKED |
| Tool sweeps, wire routes | not re-run | brief forbids those scripts | NOT CHECKED |
| bench-checks.md | searched, not read through | | NOT CHECKED |

## 4. Earlier build review (`docs/reviews/2026-12-24-final-build2.md`), read after my own findings
The older rev/ folder has no report on the build steps. By reading the README at commit 61e1266b:

| Earlier point | In the README now? |
|---|---|
| M1 lid on a box as high as the pack; antenna jack last; removal order | Yes, step 17 and the removal text |
| M2 film over the cell tops | Yes, step 0c |
| M3 charger case out of step 16 | Yes |
| M4 front plate at most 30 mm; N1 wall-screw clause deleted | Yes |
| N2 C16 and case test on the support, J8 with the lid 100 mm up | Yes, (j) |
| N3 lift the whole lid about 150 mm, then CN500 and J8 | Yes. That review found both leads allow it, so my MINOR 7 is wording only |
| Minor 2 (24 h on pack-bar nuts), 4 (J8 and J1 exceptions), 6 (120 V warning at 0a), 7 (inverter case), 8 (0.4 N·m, washers), 10 (threadlocker), 11 (two people) | Yes |
| Minor 5, J1 before the strap | Yes: 15-J1, 17, (j), the closing text and "Before you plug anything" agree |
| Minor 1, 9, 12 | 1: yes. 9: Ox-Gard at step 15 and anti-seize at step 5: yes. 12: earth leads 80 and 120: yes; the cart total in the table at the top not re-read |
| Minor 3 (1.0 N·m on 22 mm standoffs), 13 (issue text) | Not re-read |

None of my MAJOR 3 to 10 is settled there.

---
# Re-check (24 Dec 2026, README at commit 21e3e6d3)

**MAJOR 1 to 10 and MINOR 1 to 10 are fixed in the text; MINOR 11 stays by choice. No BLOCKER. Three MAJOR traps: R1 and R3 come from the new wording, R2 was there before and I missed it. No cut part, wire or fastener changes. One tool is on no list (R6).**

## MAJOR
**R1. Step 0c, "Hold the flex over them before any nut goes on". CONFIRMED by reading.**
- It contradicts the same paragraph ("one at a time", voltage after each bar) and the safety note (one bar open at a time). To hold the flex over all three, all three bars must lie loose on live cells.
- The flex's rings then touch live copper while its tail fingers are bare; the Kapton comes only in step 1. The flex also has 5 rings, and the two pack bars are not on yet, so "every ring" can't be checked.
- Fix: delete the sentence. The "B" mark and the written directions are enough. If the check is wanted: after the third bar is tightened, fingers taped first, three rings only.

**R2. The antenna jack (i2) comes before (j), and (j) puts the lid flat on its support. CONFIRMED from the earlier review's lengths; not re-measured by me.**
- With the lid flat, the coax needs about 354 mm and has 300. It reaches only with the lid tipped up (276 to 288 mm). After (i2) the jack is fixed in the lid, then (j) works on the strap, J1, C16 and the case reading with the "lid still on its support". Laying it flat pulls the U.FL off the ESP32.
- The "Closing again" text puts the jack after the strap and J1, a different order.
- Fix: in both places, one order: strap, J1, C16 and case reading with the lid flat; then tip the lid up and fit the jack; then straight over the pack, J8, lower. Keep the cardboard over the copper while the jack nut is handled.

**R3. Step 19: feeling the relay push-ons after the lid is off can pass a bad joint. PLAUSIBLE.**
- Before a hand gets there: cord out, board off, antenna, six screws, coax tie, jack, CN500, J8, lid turned. That is several minutes, and a small push-on cools in that time.
- Fix: tape a thermocouple to the pin-30 push-on's insulation before the lid closes, as step 20 does on the inverter, and read it during the 30 min. This also saves one lid opening.

## MINOR
- **R4. Step 15 order.** The sleeve on the strap is described after "8 N·m; torque stripe" and "From here the strap is live". A tired reader fits it bare. Move "Before it goes in, slide heat-shrink ..." to the start of the step.
- **R5. Wall cord in the outlet.** The heading still says "all before a wall cord ever goes in". Say "before the inlet is ever connected to the wall", and end (i) with "take the cord out of the outlet": its C13 end fits the pack's own inlet. For the 10 A earth test, measure the cord's own earth wire first and subtract it: about 2 m of 18 AWG is about 0.04 Ω of the 0.1 Ω limit.
- **R6. Thermocouples.** Step 20 uses one on the inverter, then one on the strap foot and one on the bar. I found none in the order lists, tool lists or BOM. Ask Chris if he has a two-channel meter. An uninsulated tip on live copper must not share a grounded meter.
- **R7. Step 1 retorque.** "Again at 24 h with the pack-bar nuts" stands after the sentence in which that 24 h wait is already over. Put the sense screws in before the wait.
- **R8. Step 19 does not say how the charge is started,** or that it depends on bring-up step 24 (Wi-Fi with the lid closed). At about 20 A, two thirds of 210 Ah takes about 7 h: say so, since he must stay with it.
- **R9. Step 20 retorque.** The strap nuts are under Kapton: say peel and renew. Node A (8 N·m, full pack current) is not named: add it, or say why not.
- **R10. Block without its fuse (step 8).** The stud is dead, but the block's metal strap, where the fuse sits, and its M10 nut stay at pack +. One strip of Kapton until step 15.
- **R11. Letters.** (f) is missing and (i2) is odd; nothing is lost. Stale outside the README: `docs/maker-rules.md` line 73 "step 17b" (now 20), `docs/orders-2026-12-24/other-shops.md` line 225 "step 17e" (now i2).

## What was asked
| Question | Answer |
|---|---|
| Does anything in steps 8 to 15 or bringup.md need the 5191 stud live? | No. Bring-up 22 wants B+ on J203, which arrives with the ring at step 15 |
| Can fuse and strap go in at step 15 with every lead in place? | Yes: stored service sweeps (assembly-check.txt lines 104 and 107) are CLEAR and are the same moves reversed. Sockets for both nuts clear (lines 97, 98). Not re-run |
| Stack on the stud | Same as the model: fuse top z 280.3, strap to 283.5, ring to 284.3, nut to 292.4, stud end 297.5. About 5 mm of thread is left |
| Stud dead without the fuse? | Blue Sea calls it an "isolated stud design"; no page I found says more. Meter the stud to pack − at step 8: 0 V |
| Outlet tests through the cord | Right method; wording R5 |
| J1 in step 20 | Right. Tightening does not break the B+ contact, and a loosened nut means J1 out first |
| Step 20 current | 400 W is about 35 to 40 A at 12 to 13 V. "About 40 A" is right |

All of R1 to R11 are applied in the README (main-battery, 24 Dec), R6 (thermocouples) goes into the tools question MB-56.
