# Design review, pass 7: mechanics + looks (2026-12-01, main-battery-pass7)

Basis: git 13c2780; model outputs of 2026-11-30 23:29–23:38; Blender PNGs 23:42–00:16 (**`09_section` is 20:29, older than the model**). Read-only, no builds.
Labels: **[v]** measured/verified by me from DXF, STL, KiCad or json · **[code]** · **[ds]** maker's sheet · **[calc]** · **[img]** · est. · not checked.
Scripts: `/tmp/chris-review/p7/`.

## 1. Verdict
**Not orderable: 1 blocker, 6 majors, 11 minors.** The SB175 blocker from pass 5 is really fixed in the copper, and the flex route is right. The new blocker is the same failure pattern as before: a check that cannot see the defect says PASS. The LED board's back sits exactly on the four steel rod ends.

## 2. Findings

### BLOCKER
**B1. All four compression rods touch the back of the LED board (gap 0.000 mm), on live copper.** [v]
- Rod front tails: `STACK_L/2 + 7.0` = x 162.893. LED board back face `XL0 = STACK_L/2 + LED_SO` = x **162.893** (STL bounds, both). Nut collars are 1.0 mm away. Rod axes: (y ±72, z 51.2 and 154.2), well inside the board (y ±80).
- `led.kicad_pcb`, B.Cu under each Ø6 rod end: GND over 86, 95, 86 and 74 % of the face. Under (+72, 154.2) there are also **three +5 V vias at 0.55, 1.5 and 2.4 mm from the axis**. No hole, no keep-out. Solder mask is the only insulation.
- Rods → end plates → tray / T-nuts → shell = chassis. First contact ties pack node A (and possibly +5 V) to chassis; with a worn GND and +5 V vias on the same rod end, 5 V shorts. The GND fuse does not stop the first contact: it destroys the isolation the IMD watches.
- Rods are hand-cut: ± 1 mm length moves this to 1 mm interference, which bows the board.
- Why missed: the LED-board line of `clearance.txt` is a **bounding-box** gap ("0.00 mm to body_half_A"; the true body gap is **5.4** [v]), it lists body, front plate, end plates and standoffs but not rods or nuts, it can't fail, and touching faces have zero overlap volume. pcb was told "back 7.0 mm to the end plate" and never given the rods.
- Fix, best first: (a) `LED_SO` 7 → **10** (catalog M3 × 10) and take 2 mm back from `PANEL_GAP` 2.5 → 0.5 (est., check plate flatness); box + 1 mm, rod gap 3 mm; (b) also Ø10 no-copper discs at the four rods on both layers; (c) front tails 7.0 → 6.5 with a thin nut. Do (a)+(b). Then replace the bounding-box line with a real mesh distance, rods and nuts included, and let it fail below 2 mm.

### MAJOR
**M1. The committed diffuser DXF is the wrong one, and DFM_report.txt says FAIL.** [v]
- `diffuser_f.dxf` was last committed in d59ab7e (23:20). It has all 272 vents at Ø6.0 and five open arcs in the outline. The Ø5 fix (7e2bb51, 950bea4) is only in tower17.py. Least web in that DXF by my measure: **0.37 mm** at the side notches (±70, 180.1 / 195.6). The report (a different build) says 1.00 and FAIL. README says "SCS bend rules … all OK".
- STEP, STL and renders also predate it. Nothing from `scs_dxf/` may be uploaded until one full run regenerates all of it.

**M2. SB175: size right, orientation unproven, G10 too tight.**
- [v] DXF: D, R 4.765, flat 3.43, 8.195 overall, hole to bar end 2.24; face 88.9 → 2.6 above the lid; pitch 26.8. The Anderson sketch scales to flat ≈ 3.34 from centre [ds, pixel], so 3.43 and 8.20 agree.
- Both flats on the same side matches Anderson's picture [ds]. **Which** side does not follow from the sheet: the view isn't stated (looking at the contact side or the nut side mirrors it). If the flat is wrong, the contact turns 180°, the housing must turn with it, and its moulded + lands over the − bar (est.). That is a reverse-polarity 175 A outlet, not a fit problem. ⚠️ Nothing checks it.
- G10 carries the same **Ø9.53** D at waterjet ± 0.23; the 4.57 knurl reaches 1.4 mm into it [calc]. A press fit at −0.23 keeps the contact off the copper. Open the G10 to a **plain Ø10.5 hole**; the pockets already got this logic (+0.5).
- Safe option: round **Ø9.7** in the copper too. The housing stops both contacts rotating once assembled, and orientation becomes a bench choice. Seat 61 → 53 mm², 2.8 → 3.3 A/mm² [calc, if body is Ø12.7]. Hold the housing while torquing. Or buy one 180BBS first. Never cut before one of the two.
- `fasteners17.py` prints PASS but reads CIRCLE entities only: the D-holes (ARC + LINE) and hex pockets are **not checked at all** [code]. The D "datasheet" check in clearance compares the dhole() function with numbers typed beside it [code].

**M3. "Deck 2 = one bench module" is true going in, false coming out; three things are hidden.** [code][v]
- **Lift-out list** (my count, ≈ 27 actions): J1 flex, J2, J3, J4, J5, J6, J8, U.FL; CN500; relay 30 and 87 FASTONs (P1a 36 mm and P1b 191 mm run **above** deck 2); P3 + LOAD+, P4 and P1b lug nuts; H201 chassis ring; 3 shelf ties cut, B+ post tie cut; 4 fan screws (CN100 is under the board); 4 deck screws. The shelf ties bind P1b and GND, which belong to deck 1 and the bay, to deck 2. Pulling only the BMS (4 screws, 8 plugs) is much less. State it in the README.
- **The fan is not in the module sweep.** Step 8 moves 31 parts without `fan_4020`; step 9 drops it in from above on a fixed deck. But it is said to ride on a 55 mm lead already plugged into CN100 under the board. Its final place is 0.5 mm above the wing and overhangs the deck edge by 9.8 mm to the rear wall. Likely works; unproven. Fix: a lead 120 mm long and one line, or an in-line XH pair above the board.
- **Leads block the screws on service.** [v] (95.9, −26): the LED bundle runs straight over the head (−0.3 mm from the axis). (−150, 38): the flex's horizontal run (y 32–40) is directly above. BMS (105, 7): coax. Node B: H1 (0.7 mm). Node A: chassis wire (1.9 mm). Foot nut (service disconnect): A1 6.7 and PE 7.2 against a 9 mm socket. `assembly_v17` checks a tool only against parts placed earlier and skips `flex_ccs`, so "screws reachable" holds on first build only.
- Wrong mate directions in `assembly_v17.MATE` [code]: J2 −x, J4 and J5 +x, J8 +y; the headers face **−y, −y, −y, −x**. Four plug strokes are tested sideways. `plugaudit17` has C13 pulling −x (into the charger, "1.7 mm free"); it pulls +x.

**M4. The slack and two loose holders are still there** (pass 5 M2, M5): GV14 380 mm vs 155 modelled (**225 mm**), five 150 mm lid loops, LOAD+ holder **0.95 mm from the contactor, no tie, hangs on its leads**, and its first lead passes 1.33 mm from the can. B+ b still crosses the can (2.35 side, 2.98 over) and makes the red hoop in the middle of `top`. [v]

**M5. The flex CAD is not pcb's flex, and the tail has nothing holding it.**
- Tabs in tower17 are straight 6 mm strips at the tap x; pcb's DXF has U loops to y ±43.5, crossing y 0 at tap x + 7. The interference and clearance runs therefore never saw the real outline. [code]
- I overlaid the DXF [v]: each tab lies only over its **own** potential (A = CELL1, B = CELL2, C = CELL3, ends right); no terminal screw, rail, mid-standoff or riser within 4.5 mm; the 5191 head overlaps in plan but is ≈ 22 mm above. **Vent windows: 1.0 mm** (six of them), not 1.5, and not "only at cell boundaries". A vent's real outline is unconfirmed: move the tabs to x + 8.5 or crossing nearer the boundary.
- `flex.kicad_pcb` changed at 23:50 (NTC lanes); `flex-outline.dxf` and `fab/` are 21:58. Regenerate before anyone quotes them.
- Tail clearances [v]: decks 2.5, fan 4.2, D2 screw head 4.7, posts 3.9, rear plate 6.95. Bends R 4 ✓, same sense ✓, contacts down ✓ [calc from the fold]. Nothing is threaded ✓. But "taped to the rear end plate" holds ≈ 10 mm of a 199 mm tail: ≈ 120 mm of 0.13 mm polyimide stands free in a 7 mm slot while two decks slide past with a fan hanging off. **Tape it to the inside of the rear plate, above deck 2**, until step 13. One line, no part.
- Rear float: the end plate moves 2.85 mm back, spine and rear bar move with it; bend 1 sits 2.6 mm outside the plate. OK by eye, not simulated.

**M6. LED GND fuse: right idea, wrong end, and only a third of the answer.**
- What Chris asked is "can a GND fuse solve the board being near chassis?" Honest answer: **it makes a GND double fault safe; it does not solve closeness.** +5 V (the copper facing the front) and DATA are uncovered, pcb wrote this, and Chris has only been given it as "accepted by default".
- F1 is on the LED board, so the cable, J1's joints and GND_IN (front corner, beside sheet metal) are upstream of it. At the BMS end (J5) the same fuse covers board **and** cable. 2 × 22 AWG plus 294 mm of 18 AWG GND are otherwise unfused.
- DC rating 1500 A at 150 V vs 330–420 A: adequate [ds, 2014]. It is 5 A on a 2.78 A load; below ≈ 10 A it takes up to 30 min [pcb fuse.md]: a resistive chassis leak never opens it. Detection is the IMD's job; say so.
- Not in CAD: F1 (Ø5.4 × 22.5, y −77.4, z ≈ 249–282, 1.6 mm under the 7.0 gap; clear of rods, est.) and its 31 mm hand-bent leads.
- Request ledger says "no tape, no nylon". The BMS now gains nylon screws at H202–H204. They're sound (nylon posts already), but it's a new exception, and H202–H204 are 3.5 mm against our own head + 1.0 = 3.85 (M3 button head 5.7).
- 7 mm exception: Chris did relax it for the LED board. Real gap to the shell wall is **5.4** from the board edge, copper ≈ 6 [v: STL]. The feared "0.9 mm to the notch tabs" (pcb review 1, "CAD offsets only") is an in-plane projection: the tabs are at x 171.4–173.0, the board front at 164.5, so ≈ **6.9 mm apart in x** [calc; pixels 4–5]. The exception is nearly unnecessary at the shell, and the real violation is the rods (B1), which he was never told about.

### MINOR
| # | Finding | Label |
|---|---|---|
| m1 | Hex pockets 10.5 / 13.5 / 16.5 ✓. Free turn before the corners bite ±5.4 / 4.1 / 3.3°. Fine. M6 head seat 52 mm² | v, calc |
| m2 | Epoxy instead of Kapton is README-only; `assembly_v17` step text and README step 1 still say Kapton. Two flange bolts stay Kapton-only over live cell tops: the M10 head hangs over the T5 flex tab | code |
| m3 | Bay-plate notch: header x 149.1 vs notch 147.8, y −68.15 vs −66.5: 1.3 and 1.65 mm. Header to contactor can 1.6 mm [calc]; header to coil lead 1.69 [v]. Tight triple point, OK | v, calc |
| m4 | `bends17` is a **fair** idea with two soft spots: (i) it uses the wire's centreline radius; most rules use the inside radius (R − OD/2), which puts A1 (3.1), GND (3.1), PE (3.3) under 3 too; (ii) tied or twisted bundles do not slide as free wires. It drops the last 4 mm at each terminal. State the convention | code |
| m5 | Ties: 21 placed. Untied > 75 mm: P2 167, coax 169, P4 160, P1a 143, B+ b 128, chassis 93, PE 84/89, LOAD+ b 77. Gap 160 on P1b, 145 GND, 142 P3, 109 coil. Unchanged from pass 5 | v |
| m6 | J4/J3 2.9 mm, relay 85/86 **0.7 mm** side room, PP45 + 0.8: not graspable; the relay pair isn't mentioned in the doc | v |
| m7 | 15.9 washers → + to − 10.9 and 10.1 worst case, zero margin. Bar gap 11.9. Use Ø12.7 washers | v, calc |
| m8 | `clearance.txt` "highest part 1.0 below lid" (J8 header) reads envelopes; Mini-Fit latch height not added | code |
| m9 | 5191 service check still lists `fuseholder_bplus` as "moved" though it is tied to the post; `tie_`, `w_` still in ALLOW and NOSWEEP | code |
| m10 | Fan M3 × 22, GV14 nut 1.4 mm, LED tap depth 2 of 3.175: unchanged | code |
| m11 | No D50: the flex route, deck-2 module, D-hole, GND fuse have no decision row. No torque table | v |

### The 12 runs under 3 × OD [v: re-ran bends17]
| Matters | Run (R/OD) | Why |
|---|---|---|
| **Yes** | A2 1.2 (3.4 mm) | Mains core strain at CN500 crimps. Path dips to z 280 and back up; go straight up. It is self-inflicted |
| **Yes** | P3 1.6 (9 mm) | 41 A, hairpin 38 mm behind the PP45: side load on a 261G2. The inverter's DC end faces away from its fuse: 311 mm for a 180 mm job |
| **Yes** | B+ b 1.7 | Wear on the can, 5 A side only. Delete with cut 1 |
| Yes | P1a 1.7, P1b 1.9 | Pull on 6.3 mm FASTONs. P1b 191 mm over deck 2 |
| Some | LOAD+ b 1.5, B+ a 1.8, LOAD+ a 2.3 | 18 AWG thin-wall; short, unfused in two of them |
| No | P2 2.4, P4 2.2, LED 2.5, relay 86 2.9 | Fine-strand or 22 AWG singles; accept in writing |

Lugs: P1b straight lug ✓ (lies flat, reads well). P3 90° ✓ needed for the next fuse's lift-out. Node-B loops are the neatest power wiring in the pack now.

## 3. Pass-5 status
| # | Status | Evidence |
|---|---|---|
| B1 SB175 hole | **Fixed in size; orientation open** | DXF arcs; M2 |
| M1 bolts on Kapton | **Partly** | Epoxy in README only; 2 flange bolts as before; studs not adopted |
| M2 slack | **Not fixed** (listed as "proposed") | 225 mm coil, 5 × 150 loops |
| M3 bends | **Partly** 16 → 12; some by better routing (P2 1.25 → 2.4, P4 1.8 → 2.2); button, H1 and A1 left the list when the rule changed to single wires (share of routing vs rule not separated) | bends17 |
| M4 ties | **Not fixed** | m5 |
| M5 holders | B+ tied, one strap; AC sense on wires; **LOAD+ not** | ties json |
| m1 service check | Not fixed | m9 |
| m2 pocket clearance | **Fixed** 10.5 / 13.5 / 16.5 | DXF |
| m3 ISO 4017 | **Partly**: README yes, no BOM line | bom.md |
| m4 flange heads | **Fixed** 9.4 / 11.4 | bay17 |
| m5 5191 seat | Unchanged (accepted) | code |
| m6 serration claim | Partly: "≈ a third" kept, no µ; pliers added | README |
| m7 Blue Sea hole / torque | **Partly**: conflict flagged in README; contactor-mounting l. 229 still "Ø9.525 ✓" | grep |
| m8 washer margin | Not fixed | m7 |
| m9 nut reach etc. | Not fixed | code |
| m10 thread counts | Unchanged | – |
| m11 fasteners17 scope | **Not fixed; now worse** (the D and hexes are invisible) | code |
| m12 lid gap | **Fixed**: report reads 1.0 (J8) | clearance.txt |
| Looks: straps in module/exploded | **Fixed** | img |
| Looks: motto, feet, section, labels, knots | Not fixed | §4 |

## 4. Looks [img]
**Beautiful:** module and exploded (with straps the cassette explains itself), corner, the shunt + node-B end with its two upright lugs and rainbow loom, the red/black hero silhouette, and the single-sweep flex.
**Ugly / wrong, ranked:**
1. **WE WILL WIN**: in the hero I can pick out "WE" only when told; row 2 reads "U I I I", row 3 "UINI". The letters are 1-hole strokes inside a checkerboard of equal strength, and the mid-left screw bites the first W. Light every hole around the text uniformly, or light the letters, and give it a square-on shot.
2. **Feet trims: fangs**, unchanged (the flat plane at +12 cut against the R corner, `feet()`). `08_feet` shows no feet.
3. **B+ hoop** over the contactor, LED bundle draped around the can, and chassis wire ending in mid-air: the three things the eye finds first in `top`.
4. **Labels:** "AC 1A" is cut by its own tie ("A■1A"), "B+ 5A" likewise, "LOAD+" is covered by the coil bundle. Turn the labels or move the ties 8 mm.
5. Floating: LED board + diffuser + antenna (no standoffs shown), fan, A1/A2 cores ending as cut stubs over the copper, coil lead ending beside the can, chassis ring.
6. LOAD+ holder wedged between fuse and can like an afterthought.
7. Wing of deck 2 and the rear corner: P1b, P3, button bundle and P1a form the knot; three reds cross the fan's jet.
8. **No picture shows the flex on the cells.** The new feature isn't in module, exploded or corner.
9. Section: stale, no joint, SB175 or contactor in it, text slivers ("NTS…" clipped).
10. Headers, relay and charger are blank boxes next to rendered 0603s; diffuser's bare white edge reads unfinished.

## 5. Next cuts (trade in brackets)
| # | Cut | Saves |
|---|---|---|
| 1 | **B+, LOAD+, AC-sense protection off the wires**: 100 kΩ at source for AC sense (H5) and fuses on the BMS or at the stud | 3 holders ($28), 6 crimps, 2–3 ties, ≈ 200 mm, the hoop [pcb rev; unfused ≤ 178 mm run sleeved] |
| 2 | **GND fuse to the BMS J5 end** | hand-bent F1, 2 hand joints on the LED board; covers the cable [rev B is at the fab: do it on rev C or as an in-line part] |
| 3 | GV14 leads cut by vendor to ≈ 200 mm | 180 mm, a bundle |
| 4 | Feet: 4 stick-on soles or none | 4 formed trims, the ugliest detail, step 4b |
| 5 | Fan lead: in-line XH above the board | fan-removal step; makes deck 2 liftable |
| 6 | Shelf ties hold only P3 (deck 2's own lead); P1b + GND tied to the bay plate | 3 cut-ties per service, ≈ 25 → 22 actions |
| 7 | Two PE leads → one ring with a jumper at the inlet | 1 lead, 1 crimp [mains rule check] |
| 8 | LED spacers: captive (audit #5) | 4 loose parts at a blind step |

Audit items I'd do next: **#8 (GV14), #7 (lid tie point), #4 LOAD+, #5 spacers**. #9 only with a bond proof. #6 replaced by "tape to the rear plate".

## 6. Embarrassing at a Tesla interview
1. Four steel rods drawn touching a live board, under a line that says PASS (0.00 mm).
2. A 175 A outlet whose polarity depends on an unverified D.
3. A committed DFM_report that says FAIL beside a README that says all OK.
4. Plug sweeps run in the wrong direction; a fastener check that cannot see the holes it was written for.
5. The motto.
**Would impress:** node-B end, hex-pocket joints, flex route (each tab over its own potential), cassette exploded view, the honesty in pcb's fuse.md.

## 7. Claims still false
| Where | Claim | Reality |
|---|---|---|
| README Checks | + to − 12.5; pack-mains 6.3; "iteration 3"; "SCS bend rules all OK" | 10.9; 6.4; later; diffuser FAIL |
| README | face 3.5 above the lid; open item "contact depth (89.8)" | 2.6; 88.9 |
| README | rear plate 7.95 behind; box 336.9 | 9.75; 338.7 |
| README deviations | deck-2 posts (−150, −15) … (104.5, −20); "screws reachable after the inverter is on" | (−150, −17), **(95.9, −26)** |
| README step 2, 9, 11 | "feed the flex tail", deck 2 then BMS board separately | BMS comes with deck 2; nothing fed |
| README step 15 | B+ ring under the foot nut | strap-top nut |
| README renders | 12:51–13:12 | new set not copied in |
| assembly-check.txt | plugs J2, J4, J5, J8; "[13] J2–J9"; Kapton text | M3; no J9 |
| clearance.txt | LED "0.00 mm to body_half_A" | 5.4 to shell, **0.00 to rods** |
| flex-and-connectors §2 | path "spine y −17", tail 216/221, "taped to the rear end plate"; tabs cross "only at cell boundaries" | y +17, 198.8; taping doesn't hold it; 7 mm off, 1.0 to vents |
| flex-and-connectors §4 | 18 of 26, "new numbers when the run is done" | 12 of 26 (new rule) |
| assembly-audit §1 #2, #4, §3 | third post (95.9, −24.6); "16 of 26" | (95.9, −26); 12 |
| budget.md | SCS [SCS price] / [SCS price]; deleted parts listed; flex $40; 2 holders; no bolts | [SCS price]; flex 182–282 quoted; 3 holders |
| harnesses.md §3–3b | J9, J210, B+ under foot; GV14 108, P2 148, LED 177; 20 ties; coax order 180 | gone, strap-top; 155, 167, 228; 21; ≥ 250 |
| structure.md §4 | M6 "⚠️ Not done" and the M5 table as the design | Done (D36) |
| contactor-mounting l. 229 | M10 hole Ø9.525 ✓ | model 10.3 (Eaton) |
| tower17 comments | flex docstring "spine at y −17 … charger's −y face"; "lid outer top 334.6", XR −163.95 | +17, outside; 339.3; −165.75 |

**Not checked:** a physical 180BBS, Molex 5569/FH12 heights, real vent outline, F1 in 3D, flex behaviour under cell growth, NPB-360/NTS-400P connector positions, thermal, any new CAD build, electrical findings beyond the above.
