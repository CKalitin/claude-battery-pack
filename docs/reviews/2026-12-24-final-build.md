Verdict: NOT RELEASABLE (1 BLOCKER, 5 MAJOR open). Scope: v17 option D build review (power path, harnesses, bought-part interfaces, earth wiring, assembly order and tool access), master @ 2468a784 (run y outputs b0cdac09), 2026-12-24. Independent reviewer, read only.

Sources I read myself: MEAN WELL NTS-400P-SPEC 2026-03-26 p. 3, p. 6 (the mechanical drawing, rendered at 200 dpi); Chris's inverter photos `~/chat-files/main-battery/1221-174243-*.jpg` (21 Dec), cropped; MEAN WELL's own DC-end photo `docs/img/nts400p_dc_end_meanwell.png`; `versions/v17-option-d/README.md`, `clearance.txt`, `assembly-check.txt`; `docs/harnesses.md`, `docs/harness-crimps/harness-crimps.md`, `docs/hardware-bom.md`, `docs/torque.md`, `docs/maker-rules.md`; `lanes/pcb/cables/README.md` rev AA; `cad/tower17.py`. I ran `python cad/makers17.py`: PASS with 9 OPEN rows, and all its controls were rejected as expected.

## 1. BLOCKERS and MAJORS

### B1. BLOCKER: the inverter has no base, so the four screws from under deck 2 have nothing to thread into
- **Evidence.** In Chris's photos (IMG_2199 at the AC-end corner, IMG_2200 at the DC-end corner), the NTS-400P's bottom face is its PCB. The aluminium cover is only the top and the two long sides, and the corner holes are bare through-holes in the FR4. The AC-end hole has a ring of stitching vias and the silkscreen "M5": that is MEAN WELL's φ5.5 (M5) hole, drawn in red on SPEC p. 6. The other three are φ3.5 (M3). The end view on p. 6 notes "2.5mm (Max.)" below the PCB, which is solder-side lead protrusion, not a screw-depth limit.
- **What the model does.** `tower17.py:inverter_screws` drives an M3 up from under deck 2, 1.8 mm into the unit. `maker-rules.md` row 72 reads the note as "Base screws M3, max penetration… PASS". In reality the screw tip enters a 3.5 mm clearance hole in 1.6 mm of FR4 and grips nothing. The unit would sit on its solder-side lead tips (up to 2.5 mm, carrying mains AC and 40 A DC) directly on deck 2. Nothing holds it down, and vibration loads its solder joints.
- **Fix: it changes what is ordered (hardware, possibly deck 2 and post heights), so fix before ordering.**
  - Mount from above through the four corner holes, on spacers of at least 3 mm under the PCB. MEAN WELL's 2.5 mm maximum protrusion means the unit can't sit flat on anything. No deletion avoids this part: the unit has no base.
  - A nut under deck 2 won't fit. The charger top is only 2.3 mm under deck 2 (`tower17.py` bumper note: "0.32 under deck 2 (2.3 space)"), and a DIN 934 M3 nut is 2.4 mm tall, so it would hit the charger. The screws therefore have to thread into deck 2 itself: hand-tap the four deck-2 holes M3 in the 3.175 mm G10, or press in brass inserts.
  - That removes the four screw heads under deck 2 (2.0 mm each). Deck 2 could then drop about 1.5–2 mm (delete the 1.5 mm post washer). Net, the inverter rises by about 1–1.5 mm instead of 3.
  - With the BMS board's THT tails 8.2 mm above the inverter cover today (`Z_BMS` note), a 3 mm rise would leave 5.2 mm, under the 7 mm rule. Re-run clearance either way.
  - The M5 FG hole takes the M3 with a washer. Leave it unconnected: deck 2 is G10 and there is nothing earthed there (see M2).
- **Check that should have caught it.** The maker-rules row was taken from the drawing text without the photo. Add a makers17 row type, "bought part's mounting face: tapped / through / none", backed by a photo citation. Add a positive control: plant "base screws" on a part flagged "PCB bottom" and expect it to be rejected.

### M1. MAJOR: the inverter's DC input is a 2×2 Powerpole with two internal 40 A fuses, but the harness mates one pair
- **Evidence.** SPEC p. 3 "FUSE (Internal) 40A*2"; p. 6 left end view shows 2 × 2 housings; photo IMG_2200 and MEAN WELL's photo show 2 red and 2 black PP45 housings, each with a contact, and two stacked 40 A blade fuses beside them. C13 and C14 (harnesses.md, cable sheets rev AA) are one red 1327 and one black 1327G6, each with one 261G2-LPBK on 10 AWG.
- **Numbers.** 400 W ÷ 0.91 (MEAN WELL's efficiency figure) = 440 W of input.
  - At 13.2 V that is 33 A, at 12.0 V 37 A, and 44 A at the 10 V cut-off. MEAN WELL's typical figure is 40 A.
  - If each red contact feeds its own fuse (the likely layout ⚠️, not visible from outside), one 40 A blade carries 33–44 A continuous, inside a warm box. Blade fuses are normally run at about 80 % of rating, about 32 A ⚠️ (general practice, not re-read), so the fuse ages or blows at 400 W. The step-17b one-hour 400 W heat test is exactly the case that would trip it.
  - One PP45 contact would carry 33–44 A against its 45 A rating, at the limit.
- **Fix: changes what is ordered, so fix before ordering.** Fill both positions: C13 = 2 × 10 AWG red into two 1327 housings dovetailed together, C14 the same in black. At the pack end, either two PN10-56R-D rings on each stud (re-check stud length, about +1.3 mm a ring ⚠️) or one 8 AWG-class M8 ring with both wires in it. That is +2 housings, +2 contacts, +2 leads, and it re-routes into a crowded corner.
  - The alternative is to declare the inverter limited to about 250 W, which already appears as the step-17b fallback. That only stands if Chris accepts it in an issue.
- **Check that should have caught it.** None counts mated positions against the device's header. Add a "header positions vs mated contacts" check to make_sheets.py chk_board, extended to bought parts.

### M2. MAJOR: the inverter FG is wired to PE, against v14's still-open rule, and whether DC − connects to FG is unmeasured
- **Evidence.** MEAN WELL gives DC I/P–AC O/P 3.0 kVAC and AC O/P–FG 1.5 kVAC, but no DC I/P–FG rating (SPEC p. 3). `docs/v14-design-notes.md` lines 79–94 concluded: "Assume the DC input is referenced to FG and the case… Do not connect the inverter's FG terminal to anything", with an arrival continuity check. v17's C16 wires CN500-1 (FG) to the outlet G lug, which goes through the lid splice to PE, the chassis and H2b's IMD reference.
- **Consequence.** If DC − is tied to FG, pack − is hard-bonded to the chassis through C16:
  - the IMD reads a dead short at first power;
  - the antenna jack check ("jack body to plate OPEN", step 10b) fails;
  - the floating-chassis concept is gone.
- **Test now (Chris has the inverter, about 2 min, ohmmeter).** Measure from CN500 pin 1 to: a black PP45 contact, a red PP45 contact, the M5 star land, the cover, and the DC-end stud (see M-note below).
  - Open (more than 1 MΩ) from CN500-1 to both DC contacts: keep C16 as drawn.
  - Continuity to black: delete C16's FG wire and leave CN500-1 empty. The outlet G stays on PE through C17's outlet lead. Best part is no part, and no other change is needed. C16 is a vendor cable on the order, so settle this before ordering it.
- **The DC-end "M-screw" (photo IMG_2200, between the red and black PP45 stacks).** It is an M3-size threaded stud standing up through the PCB, with a flat washer and hex nut at the top of the housings (nut about 5.5 AF by scale against the 7.9 mm housing ⚠️). It is **not on MEAN WELL's drawing**: the drawing's DC-end M3 hole is the bottom corner mounting hole, not this.
  - The most likely reading is that it clamps the PP45 housing stack to the PCB ⚠️. It could also be tied to −V or FG.
  - Our earth plan lands nothing on it. That is correct whatever it is, as long as nothing else touches it.
  - Measure it in the same continuity test (stud to black, red, FG). The model treats the inverter as a plain box and doesn't include it. Its tip stands about 4–5 mm above the housings, so P3/P4 ring tongues and the BMS post near (95.9, −26) must stay clear of it.
  - If it is at −V, it counts as pack copper for the 7 mm rule to chassis. With the inverter cover at PE, it would be about 4 mm from the cover lip (by scale ⚠️). That is the maker's own spacing, so accept it.

### M3. MAJOR: no tool on the tool list reaches the 7.5–8.47 N·m joints, and the sockets aren't listed
- **Evidence.** `docs/hardware-bom.md` T1 to T8 tops out at T3, the Wiha 0.8–5.0 N·m. These joints need more (torque.md, README steps 5, 7, 8, 13, 15):
  - GV14 M8 nuts: 8 N·m;
  - Blue Sea stud nuts (5191, 2151 ×2, strap top): 7.5;
  - node A: 8; node B: 8; Z-strap foot M6: 8;
  - 5191 and 2151 M10 mounts: up to 8.47.
  That is about 12 joints. Line 289 mentions "a torque driver for 0.4–8 N·m, a deep 10 mm socket", but neither is in the T table.
- **Sockets needed** ⚠️ (check each nut on arrival):
  - 10 mm deep for the 16 cell nuts (Docan nut size unconfirmed);
  - 13 mm for M8 and the GV14;
  - 1/2" for Blue Sea's own 5/16-18 nuts, if they are imperial (torque.md: pitch unconfirmed);
  - 16 and 17 mm for M10 (the assembly check models a 23.5 mm OD socket on the 2151 M10 thin nut);
  - 7/16" if the SB175 ¼-20 nuts are imperial;
  - a 13 mm open-end or pliers to back the flange bolts.
- **Fix: order item, no design change.** Add a ¼" or ⅜" click torque wrench covering 4–10 N·m and the socket set to the T table and the cart. Without it, the build stops at step 5.

### M4. MAJOR: the charger relay is held by one M4 into a brass insert in a nylon post, while up to 100 N of push-on force acts at a lever arm
- **Evidence.** TE V23134 Rev 0217 p. 2 rates the terminals at "push force 100N", "resistance to bending 10N", "torque 0.3Nm". README step 9a has the four push-ons (30, 85, 86, then 87 at step 12) go on along −y after the ear is screwed down. The ear screw is on pin 30's side, and pins 85, 86 and 87 sit about 15–30 mm from it (⚠️ by the TE drawing scale in the model).
- **Numbers.** An 80 N push-on (IEC 61210's 6.3 mm maximum ⚠️, from memory) at 25 mm gives about 2 N·m about the single screw axis.
  - The clamp friction of an M4 at an unknown torque into a brass insert in nylon (maker-rules row 88, OPEN) is about 1–2 N·m at plausible preloads.
  - So the relay can spin, or the insert can spin in the post.
  - The stiff 10 AWG FEP leads, bent at R 13.4 right behind 25 mm receptacles, can also put more than 10 N sideways on a tab.
- **Fix: build procedure only, no part.**
  - Push all four receptacles onto the relay in the hand before the ear screw goes in: P1a, the coil pair, and P1b with its ring end parked.
  - Pre-form each 10 AWG lead to its final shape before pushing it on, so no lead springs against its tab.
  - Then place the relay and fit the screw, snug plus ¼ turn, with a finger on the relay body.
  - Twist test: 1 N·m by hand on the relay body; it must not move.
  - This also closes the open "relay twist test" leftover.

### M5. MAJOR: the mains tests need instruments that are not bought, and the two bond-test procedures disagree
- **Evidence.**
  - README "Lid mains wiring, Chris-built" (6): "⚠️ Needs an insulation tester, not yet bought" (500 V DC, ≥ 100 MΩ).
  - Bond test, step 16: "≥ 10 A for 60 s, ≤ 0.1 Ω" (enclosure.md line 92).
  - Item (5) of the same README: "Pass 1 A from a bench supply and read under 100 mV".
- **Consequence.** The lid harness lost the vendor hipot when Chris took the home build (MB-44). These two tests are the only safety check on a harness he solders himself, and without the tester the build cannot finish safely.
- **Fix: order item and doc fix.**
  - Buy a 500 V insulation tester.
  - Pick one bond-test current. 10 A is the enclosure.md rule, so the bench supply must do 10 A, or a 10 A source is needed.

## 2. MINORS and NOTES
- **m1. AC sense: 22 AWG crimped with 10 AWG in one DNF10-250FIB-D.** Panduit approves only pairs of 14, 16 or 18 AWG in it. A 0.33 mm² strand beside 5.26 mm² is barely compressed by a 10 AWG die.
  - Fix (procedure): strip the 22 AWG to twice the barrel length and fold it back on itself (doubled, 0.66 mm²), lay it along the 10 AWG, crimp, then pull 36 N on the 22 AWG.
  - The sample crimps before the real one are already planned; keep them.
- **m2. Bus_A hand tapping M3 in 3.175 mm C110.** Copper is gummy, and a broken M3 tap scraps the bar. bus_A is ordered ×3 with no spare.
  - Fix: order a 4th bus_A (about USD 25) or a spare M3 spiral-point tap. Do the tapping the day before.
- **m3. Old review leftovers, judged:**
  - **Relay twist test:** covered by M4.
  - **Outlet lead anchoring ⚠️:** the leads are wrapped through the lug holes before soldering (mechanically secured) and tied 20 mm below. Acceptable for a lid opened rarely: MINOR. Add one tie from the A2 bundle to the A1 bundle so the 150 mm loop pulls on the bundle, not the lugs.
  - **Clearance WARNING without a failing positive control:** MINOR. The check stays blind until a planted fault fails it.
  - **PE rule prints 2 not 2.5:** NOTE, since the measured 6.0 mm passes either value; correct the printed rule.
  - **A2 trunk bend 0.8 × OD:** MINOR. Flexible 18 AWG stranded takes its own radius, and the 150 mm loop absorbs the length difference. Dress it by hand at R ≥ 3 × OD.
  - **Antenna stub thread depth 5.8 mm by scale ⚠️:** MINOR. Step 10b already bench-fits it before assembly, with a fallback 0.25 mm flat nylon washer. That washer is not on the hardware BOM: add 2.
- **m4. Makers' rows still OPEN** (makers17: 9). Which matter for the build:
  - **Relay M4 torque (row 88):** matters, see M4.
  - **Outlet panel thickness, cut-out and G-lug two-wire fit (rows 99–101) and the Q2-F3X sleeve (row 103):** matter at step 17. They are settled on the bench with the bare outlet, but must be done before the C16 leads are soldered (10 min). The panel margin is only 0.03 mm at the coated worst case, so if the latches won't seat, scraping coat is the plan.
  - **P21 bumper temperature:** doesn't block the build; it is a first-charge check.
  - **Shunt NO-DOC:** matters for one fact, the M8 bolt thread and hole size of node A and node B. Measure now, since the shunt is in hand.
  - **HARNESS-PARTS and BOARDS DELEGATED:** pcb's side. Its cable maker-rules had 35 OPEN on 7 Dec; ask pcb for today's count before the vendor order.
- **m5. One evening is optimistic.** The README has a 24 h bond re-test, a 1 h heat test, a GV14 re-torque after the first 175 A run, and epoxy round three hex heads that must cure before the bay plate is flipped. 5-minute epoxy needs about 1 h to handle ⚠️.
  - Do the epoxy and the bus_A taps the evening before.
- **m6. Unfused-tap and density numbers, recomputed:**
  - Z-strap: 15 × 3.175 = 47.6 mm², so 175 A gives 3.68 A/mm² and 210 A gives 4.41 A/mm². Matches the README.
  - W3 (unfused run): B+ 140 + 35 = 175 mm ≤ 178. AC sense 131.7 + 5.2 = 136.9 ≤ 178. PASS.
- **m7. Cell terminal stack (stud 15.2 ± 1 above the terminal face).**
  - Stack: bar 3.175 + DIN 127 M6 flattened 1.7 + nut 5.2 (ISO 4032 maximum; Docan's nut not measured ⚠️) = 10.1 mm. That leaves 5.1 mm of thread past the nut (4.1 at −1).
  - Deck 1 is 21.26 mm above the terminal face, so it clears the stud tips by 6.1 mm (5.1 at +1). PASS.
  - Torque 4 N·m: Docan publishes none ⚠️. EVE's 6 N·m is for its own pole, not a welded stud, so stay at 4.
  - Unchecked: whether the stud's weld fillet or collar fits the bar's Ø6.6 hole and slots (see §4).

## 3. PASS / FAIL / NOT CHECKED (my scope)
| # | Item | Verdict | Note |
|---|---|---|---|
| 1 | Cell stud stack, thread engagement, deck-1 gap | PASS | m7 |
| 2 | Cell nut torque source | FAIL (⚠️ no maker value) | 4 N·m interim; ask Docan again, or test-torque one spare stud |
| 3 | Copper current density at necks | PASS | ≤ 4.4 A/mm² at 210 A; temperature rise not computed ⚠️ |
| 4 | Contact area at the cell terminals | NOT CHECKED | LF105 pad size not read this pass |
| 5 | Blue Sea 5191/2151 stack, torque ≤ 8.47 N·m | PASS | Blue Sea's supplied nuts; thread pitch ⚠️ |
| 6 | MRBF lift-out | PASS | assembly-check and clearance.txt, 150 mm |
| 7 | GV14 held by its studs only | PASS (deviation, MB-35) | stud 15.7 by scale vs a 14.4 stack ⚠️: measure |
| 8 | Relay mounting and push-on loads | FAIL | M4 |
| 9 | Tesla shunt bolts and thread | NOT CHECKED | no drawing (NO-DOC); measure |
| 10 | SB175 contacts and D-flat direction | NOT CHECKED | README open item; check a real 180BBS before the copper is cut |
| 11 | Inverter mounting | **FAIL** | B1 |
| 12 | Inverter DC connector (TB1 2×2) | **FAIL** | M1 |
| 13 | Inverter FG and earth plan | FAIL until measured | M2 |
| 14 | DC-end M-screw identified and covered | PASS conditionally | M2 note; nothing lands on it; measure |
| 15 | Charger terminal block and ferrule | NOT CHECKED | positions ⚠️ (README); DT-66 sibling data |
| 16 | 10 AWG: 1332-10 OD 3.68 vs PP45 (≤ 4.45), DNF10, PN10 | PASS ⚠️ | OD from a DigiKey parameter: measure |
| 17 | Bend R 13.4 = 3.6 × OD | PASS (in-house 3 × OD) | |
| 18 | AC sense two-wire crimp | FAIL vs Panduit's pairs table | m1; pull test decides |
| 19 | TE 35605 with four 18 AWG | PASS | CMA 6,480 within 5,180–13,100; bundle 6.8 in a 7.62 sleeve |
| 20 | Crimp tools match terminals (home-build set) | PASS ⚠️ | iCrimp tools unproven on the terminals; sample crimps and pull tests are in the plan |
| 21 | Torque tools cover every joint | **FAIL** | M3 |
| 22 | PE stacks, tools, sequence | PASS | positive controls on record in assembly_v17 |
| 23 | Build order top-down, sweeps | PASS (geometry) | assembly-check CLEAN; blind to B1 (inverter fastening) |
| 24 | Mains tests possible on the night | FAIL | M5 |
| 25 | Maker OPEN rows | FAIL at release | 9 OPEN; m4 |
| 26 | Irreversible steps | PASS with care | epoxy on the joint-bolt heads, adhesive bumpers, Loctite on the antenna nut; all have recovery paths |

26 judged: 13 PASS (1 by accepted deviation, 1 conditional, 1 geometry-only, 1 with care, 3 with ⚠️), 9 FAIL (2, 8, 11, 12, 13, 18, 21, 24, 25), 4 NOT CHECKED (4, 9, 10, 15: no drawing, or not read in the 60 min).

## 4. Build-night risks (rough minutes lost)
1. Inverter mount (B1) not redesigned: build stops at step 9 (open-ended).
2. No 8 N·m torque wrench or imperial sockets: stops at step 5 (until a store opens).
3. C16 FG wire turns out to short pack − to PE: the IMD alarms at first power; cut the wire and re-test, 20 min.
4. Relay spins or a tab bends during push-on (step 9a/12): 15–30 min, and possibly a replacement relay.
5. Broken M3 tap in bus_A: 30 min, and the bar is scrap without a spare (m2).
6. Two-wire pin-30 crimp fails its pull test: re-crimp, 10 min each; keep 3 spare DNF10s.
7. Outlet won't latch in the coated lid (0.03 mm margin): scrape coat, 15 min.
8. 10 AWG FEP stripping and insulation grip: thin FEP can tear and slips in insulation sleeves sized for thicker wire. Practise on offcuts: 15 min.
9. Epoxy cure on the three joint-bolt heads blocks step 5: 60 min if not done the day before.
10. Ferrule length vs NPB-360 terminal depth: re-terminate, 10 min.
11. Antenna thread engagement: swap the washer, 5 min (if the washer was bought).
12. Lid harness: six solder joints and boots, plus the four-lead TE 35605 crimp: about 45 min in total. Plan it, don't hurry it.

## 5. Measure or test on arrival (most of the inverter items can be done today)
1. **Inverter, now:** confirm there is no base plate under the PCB; continuity from CN500-1 to the PP45 black and red contacts, the M5 star land, the cover and the DC-end stud; continuity between the two red and between the two black PP45 contacts; measure the DC-end stud's thread and height.
2. **Tesla shunt:** node A and B hole Ø and thread (M8?), plate thickness.
3. **Docan cells:** nut AF and height; stud thread length to the base, and any weld collar against the bar's Ø6.6 hole and slots.
4. **GV14:** stud length above the terminal face (15.7 by scale vs the 14.4 stack).
5. **Blue Sea 5191 and 2151:** stud thread (5/16-18 or M8) and the nut AF.
6. **SB175 180BBS:** D-flat direction, before the bay copper is cut (README open item).
7. **CNC Tech 1332-10:** OD (3.68 ⚠️) against PP45 ≤ 4.45 and the DNF10 sleeve.
8. **TE V23134:** tab width 6.3 (push one receptacle on), and the ear hole Ø for the M4.
9. **NPB-360:** terminal block positions, V+ and V− terminal depth for the 12 mm ferrule pin, side-screw depth.
10. **Qualtek 738W-X2/35:** bare press-in to the coated lid, and the G-lug hole taking two 18 AWG.
11. **Crimp samples:** three each of Mini-Fit (vendor) and PN10, DNF10 two-wire, TE 35605 four-wire and 261G2, pulled at the sheet values.
