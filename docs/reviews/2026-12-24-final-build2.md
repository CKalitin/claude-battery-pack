<!-- Fresh reviewer, 24 Dec 2026. All 4 major and 13 minor points were applied to the README the same night, except minor 5, a question that is with pcb. -->
**Verdict: the pack can be built from this README after two assembly steps are reworded (the lid, and the cell-top film). No order has to wait for a build-order fault: MB-28, MB-30, MB-32, MB-54 and MB-55 can go. MB-31 is already on hold for the separate mechanical review; nothing here changes a part in it.**

Read as the builder, 24 Dec 2026. README checked at repo commit 3142cf55 (one line, 9b, changed since 3bb33ad4). Geometry is my own, from the STLs in `cad/out_tower17/stl`. "R:113" means README line 113. I ran no full check: "stored" means I read main-battery's result and did not repeat it.

Count: 0 BLOCKER, 4 MAJOR, 13 MINOR.

## MAJOR

### M1. The lid cannot lie "on the bench beside the pack's front end". CONFIRMED for the mains lead, by straight-line distance
- **Where:** R:113 (step 17), R:116 (taking the lid off later).
- **Mains lead C15, 350 mm.** From the charger plug (about x 124, y 80, z 240) to the front plate's top edge (z 376 to 391) is 151 to 160 mm in a straight line. I allow 30 mm for bends and the stripped end. That leaves 160 to 169 mm outside, so the ends reach down to z 207 to 231. The bench is at z −31, about 240 to 260 mm lower.
- **Antenna coax, 300 mm.** R:116 says the lid "stays on two leads". There is a third: the coax is still on the lid. From the board to the plate's top edge takes 160 mm plus about 7 mm to cross it, which leaves 133 mm. The jack is another 119 mm in from the lid's front edge. So the lid can only sit level with the plate top, with about 14 mm spare. Lowered to the bench it pulls the tiny U.FL plug off the control board.
- **The 30 mm lift.** R:116 says raise the lid 30 mm, then snip the coax tie and unplug CN500 and J8. The lid's side skirt hangs to z 297.3 and the body wall ends at z 317.8, with tabs to z 324.4. At 30 mm the opening is 9.5 mm at the wall and 2.9 mm at the tabs. No hand fits.
- **Smallest fix, words only:**
  1. Rest the lid on a box about 300 mm high at the front end, not on the bench. Try the C15 reach before soldering.
  2. Move (e), the antenna jack, to after the mains tests (g) to (i), just before (j).
  3. Taking it off: lift the −y side about 80 mm, snip the coax tie, then take the jack's nut off and leave the jack on its cable. Then unplug CN500 and J8 and move the lid.
- **Orders:** none. The coax and the wire lengths stay. (Three feet of C15 wire per colour is bought and 350 mm is used, so a longer lead would also be covered.)

### M2. The film over the cell tops is never fitted. CONFIRMED
- **Where:** R:86 (step 0c). The README names the 9 insulators between the cells, but not `mylar_cap` (bom.md:18, one piece, bought in MB-31).
- **Evidence:** the film lies at z 189.0 to 189.3. The series bars start at z 194.0, above it. Each stud passes through a 24 mm hole in the film. Once a bar is on, the film cannot go in without taking all the bars off again.
- **Why it matters:** it is the insulation between the cell tops and anything dropped under the bars.
- **Fix:** in 0c, before the dry fit: "Lay the cell-top film over the studs, large windows over the vents." In the same step, name the G10 floor under the cells and delete "in the tray": the tray no longer exists.

### M3. Step 16 tests an earth joint that does not exist yet. CONFIRMED by reading
- **Where:** R:112. It asks for ≤ 0.1 Ω from the front earth stud to "the charger's case".
- **Evidence:** the charger stands on brackets on the G10 deck. The only earth I found is C15's earth wire, which joins the others at the lid splice in step 17 (d). At step 16 a correct pack reads open.
- **Risk:** the builder hunts a fault that isn't there, or learns to ignore a failed earth test.
- **Fix:** delete "and to the charger's case" from step 16. Step 17 (h) already tests it at the right time.

### M4. The front-plate service step pulls the earth lead tight. CONFIRMED
- **Where:** R:170 ("slide the plate 40 mm forward on its leads"), R:68 (old limits).
- **Evidence:** I ran the project's own lead check at 40 mm. `w_pe_bf` (125 mm) needs 88.4 mm. It has 82.2 mm with the 5 mm bend allowance and 87.2 mm without it. The pack's body earth runs through this lead.
- **The build itself is fine, with almost nothing spare:** at the parked distance of 32.55 mm the lead needs 82.0 of 82.2 mm.
- **Fix:** write "at most 30 mm" and check that the plate can be worked on there; if it can't, take the lead's wall screw off first. In R:68 replace "83 / 103 / 103 mm" with 82 / 78 / 78 mm.
- **Orders:** none. A longer lead would come out of wire already bought (6 ft, 4.6 ft used).

## MINOR
1. **0c needs parts that are listed later (R:86).** The dry fit uses the captive M4 nuts under the deck-1 standoffs (named in step 1) and the finished power bay on its 5 standoffs (named in step 2). Say so in 0c.
2. **24 h re-torque is missing for the 4 pack-bar nuts (R:90).** `docs/torque.md`:33 asks it for every copper joint. The wait in 0c covers only the series bars. Add "wait 24 h, 4 N·m again" to step 1, before deck 1 covers them.
3. **Fallback standoffs are weaker (R:92).** The 22 mm aluminium ones allow 1.0 N·m (hardware-bom.md:142). Step 2 says 1.2 N·m. Add "1.0 N·m if the 22 mm ones are fitted".
4. **R:124 contradicts step 15-J1 (R:108).** It says J8 is the one exception to "never plug live". J1 is plugged with the Z-strap in, on purpose. Name both exceptions.
5. **Z-strap goes back in with J1 plugged (R:111, R:115).** I found no harm: the recorded reason for "J1 last" is that the board needs its ground first, and ground stays on J3. PLAUSIBLE only; one line from pcb would settle it.
6. **0a's inverter check (R:81)** has 120 V AC on an open header. Add the warning that 15-J1 already has.
7. **The inverter's own case is not in any bond test.** Its earth arrives with CN500 at 17 (j). Add it to (k) while the lid is still open.
8. **Small torques and washers missing in step 17:** the two inlet M3 screws (0.4 N·m), and the 6 washers under the lid screws.
9. **Bought but never used in a step:** the contact paste for the copper and aluminium joints, and anti-seize on the SB175 nuts. Say where, or don't use them.
10. **Threadlocker on the 4 hold-down screws** is only in a note (R:196), which also gives the wrong step: "0c" should be step 1.
11. **Lowering about 22 kg of live module by hand (R:90)** has no lifting method. Say two people, or a strap under the end plates.
12. **Old numbers:** R:17 says USD 1,826, the cart is 1,875.74. R:201 gives earth leads of 60 and 90 mm; the cable sheets say 80 and 120. Cut from the sheets.
13. **MB-30's text** puts the black bumpers between the end plates and cells. They go inside the side walls (R:71). Right part, wrong words.

## The earlier review (`build2.md`: 1 BLOCKER, 11 MAJOR)
| Item | Status by reading the present text |
|---|---|
| B1, bars could not go on in the written order | Fixed: dry fit in 0c, bars for good in step 1 |
| M1 to M5 | Fixed (cell meter check, SB175 polarity in steps 5 and 15-P, contactor check on the bench, mains tests before closing) |
| M6, J8 order | Fixed: J2 to J7, then J1, then J8 |
| M7 to M10 | Fixed (inverter plugs, crimps at 0a, relay at 9a, washers and spacers named) |
| M11, deep sockets | Fixed: in MB-55 |

The fixes are real changes of order or parts, not only new wording. Two of its minors are part done: the hold-down note (my minor 10) and m9.

## What changed last
| Item | Result |
|---|---|
| Rear chassis ring toward the side wall | PASS. R 0b and 9b, harnesses.md:149 and sheet C03 (140 mm) agree. Fan sweep: stored CLEAR |
| Parked front plate, 125 mm lead | PASS by 0.2 mm; service slide FAILS (M4) |
| Relay push-ons at 9a | PASS. The driver path to the relay screw is clear to 4 mm radius of everything fitted by then |
| Antenna and coax with the lid | FAIL (M1) |
| Lid off for a fuse change | FAIL as written (M1); the fuses themselves are clear |
| Strap and every MRBF fuse out, all leads in place | PASS, stored; not repeated by me |

## Orders
| Order | Must it wait for a build-order fault? | What I checked |
|---|---|---|
| MB-28 DigiKey | No | 58 lines add up to CAD 865.33 before tax; cable parts cover the sheets with spares |
| MB-30 McMaster | No | Sizes and counts against the steps; text slip only (minor 13) |
| MB-31 SendCutSend | Not for this. It is on hold for the mechanical review | Total agrees with bom.md; no finding changes a cut part |
| MB-32 Bolt Depot | No | 33 lines cover every screw the steps name |
| MB-54 four shops | No | Totals add up |
| MB-55 local tools | No | Totals add up; the bench supply, insulation tester and small tools are asked in MB-56 |

## Everything else checked
| Item | My number | Requirement | Result |
|---|---|---|---|
| Cell nuts | 12 + 4 = 16 | 16 studs | PASS |
| Cell nut torque | 4 N·m | EVE maximum 6 N·m | PASS |
| Flex tap screws | 0.55 N·m, ±6 % gives 0.583 | 0.6 N·m maximum | PASS |
| Step 12 busbar screw | 5.5 mm stack | M4 × 6 | PASS |
| Hold-down screw access | 35.8 mm under the heads (README) | 2.5 mm L-key | PASS, not re-measured |
| Every sweep and socket | stored CLEAR | assembly-check.txt | NOT REPEATED (heavy run) |
| Copper and mains distances | stored PASS, mains 6.4 mm | ≥ 6 mm | NOT REPEATED |
| Real wire stiffness, hand room | none | none | NOT CHECKED: needs the parts |
| Cable sheet C08 | none | none | NOT CHECKED: not read |

