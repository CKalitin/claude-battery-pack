**The SendCutSend order may be paid: all 23 cut files match the final model and their mating parts. 0 BLOCKER. 2 MAJOR are open; both can be fixed without changing a cut part.**

Verdict: NOT RELEASABLE for the build (0 BLOCKER, 2 MAJOR open). RELEASABLE for the SendCutSend order.

Scope: v17 option D at eddf4627. `git diff` shows no change since then in `cad/`, the cut files, the STEP file or `clearance.txt`. Numbers come from my own scripts on the STLs and DXFs, unless marked as read from the project.

Counts: 34 rows judged: 27 PASS, 3 FAIL, 4 NOT CHECKED.

# Findings

## MAJOR 1. Deck 1 and the bay plate have 0.02 mm to pass the new insulated ring sleeves on the side walls. CONFIRMED in the model; the sleeve size is scaled, so the real gap is unknown
- **Where:** `w_pe_brl_AR`, `w_pe_brl_BR`, `w_pe_brl_BF` (Panduit PN18 rings on the wall nuts, z 304) against `deck1` and `g10_bay` (edges at y ±79.0).
- **Evidence:** the sleeves reach in to y ±79.02. In plan the gap is 0.03, 0.03 and 0.02 mm to deck 1, and 0.02 mm to the bay plate at AR. Both plates are lowered past the sleeves (README steps 2 and 5). The room between wall and plate edge is 6.40 mm; the sleeve's mouth is 6.2 mm, plus 0.21 mm to the wall. `harness17.py:54-56` says the sleeve radii are scaled from the drawing, not dimensioned. The side bumpers let the module sit 0.45 mm to one side, which is more than the gap.
- **Effect:** the plates scrape or catch on the earth rings of all three wall joints. No torque tool reaches those joints afterwards.
- **Why the check missed it:** `assembly_v17.py` reports only overlaps above 1 mm³, so a 0.02 mm gap reads CLEAR.
- **Smallest fix:** drop the insulation on these three rings. Use Panduit's uninsulated M3 ring; the project's cable notes give Ø3.56 mm for the bare M4 barrel, which would leave about 1.3 to 2.7 mm, depending on how the barrel sits on the tongue. They also accept a bare barrel here, because it is at earth potential inside the earthed shell. Confirm the M3 part number and barrel length; the parked slack of `w_pe_bf` changes with it. No cut part changes.
- **Check to add:** a minimum gap of 0.5 mm in plan for every lowered part. It must fail on today's model.

## MAJOR 2. Two places break Chris's rule "pack copper to chassis ≥ 7 mm", and the project's check doesn't look at them. CONFIRMED
- **Rule:** `docs/owner-requirements.md:50`, "by distance, not plastic insulation".
- **a) `bus_A` to the rear deck-1 standoff at (−149.1, 48): 6.2 mm in the model.** The bought standoff is 6 mm across flats, not 7, so the real gap is 6.6 to 7.1 mm depending on how it is turned.
- **b) Cell stud at (19.7, −33.5) to the charger's foot screw at (29.05, −28): 5.0 mm** with a 20 mm stud, 6.7 mm with the 15.2 mm stud in the model. The foot screw touches the charger's case, which is earthed. The stud's tip (z 214.0) stands higher than the bottom of the screw head (z 213.3).
- **Effect:** no shock or arcing hazard at under 15 V. It is an owner rule not met.
- **Why the check missed it:** `clearance_v17.py:122` tests only pack + and pack −. The series bars get an information line against pack copper, and the cell studs are in no set. "Pack copper to chassis 7.6 mm, PASS" is true only for + and −.
- **Smallest fix:** a) turn a flat of the standoff toward the bar. b) Two nylon M3 × 16 foot screws and nuts remove the metal; check that they hold the charger. Or Chris accepts both gaps as they are, which I would recommend. No cut part changes either way.
- **Check to add:** put `bus_A/B/C` and studs drawn 20 mm long into the copper-to-chassis test.

## MINOR
1. **The flex tap margin is overstated. CONFIRMED.** `docs/cells.md` says the taps use at most 80 % of the limit for 0 to 0.2 mm loss per cell. That is one of the two models in `tap_move.py`. The other, where each bar follows the stud in its round hole, prints 113 % for the same best cell order. With bar C turned end for end, as the README orders, I get 122 %, and 104 % for the best order I could find. The present tap position is still the best one, so no cut file changes. Fix: correct the sentence, and tell the builder to centre the tap holes under the flex before tightening the cell nuts; each round hole gives ±0.3 mm.
2. **Deck 1's rear slots allow little forward travel. PLAUSIBLE.** They take 0.6 mm (0.4 mm slot plus 0.2 mm hole play). A loss of 0.2 mm per cell under clamping, which the flex study assumes, moves the rear plate forward 1.0 mm. Fix: put 2 of the 4 spare Mylar spacers (0.254 mm each) at the rear end plate if the clamped stack is shorter than 290.2 mm.
3. **Captive M4 nuts stick out of the end plates by 0.065 mm at two corners. CONFIRMED.** They are 8.08 mm across corners in a 7.95 mm plate, against the Mylar. Fix: file any corner that stands proud.
4. **The body STLs lack the 1 mm relief slots beside the tabs that the cut files have. CONFIRMED.** The cut files are right. No action for the order.
5. **`w_pe_bf` has 0.2 mm of spare length while the front plate is parked** (read from `assembly-check.txt`, after its own 5 mm allowance). The README says so. Cut it to the long side of its tolerance (125 −0/+5 mm).

# What was checked

| # | Item | My number | Requirement | Result |
|---|---|---|---|---|
| 1 | Overlaps, all 263 parts, 2,967 pairs within 8 mm | 77 pairs deeper than 0.03 mm: leads in their own plugs, rings or sleeves, bundled leads, studs in their own blocks, mesh errors (row 2), and MINOR 3 | no real clash | PASS |
| 2 | `w_h2_gnd` and `w_h3_relay_85`, whose first result was wrong because of mesh sign errors | re-measured: GND lead 0.9 mm or more to anything but its own ring and plug; relay lead 2.6 mm to P1b | no clash | PASS |
| 3 | ALLOW list | the wire entries are leads touching or entering their own part; the flex drawn on its unstretched pitch is explained | physically true | PASS |
| 4 | WALL_GAP | `w_a1_ac_in` 4.5, `w_a1_ac_rib` 3.3, `w_p2` 3.7 mm past y 79; 1.9 mm or more left to the wall for A1 | inside the wall | PASS |
| 5 | DEFLECT and PARK | flex tail taped up and leads crimped in the barrels they ride with are believable; the wall sleeves are not covered | every passed part clears | FAIL, MAJOR 1 |
| 6 | Antenna | jack and nut 0.82 mm from the lid through insulators; coax 0.3 mm or more to parts; 300 mm bought length against 285 mm route (read) | no contact with the lid | PASS |
| 7 | Inverter + and − leads (`w_p3b`, `w_p4b`) | touch at the modelled 4.46 mm OD, both insulated; the real OD is 3.68 mm | insulated contact | PASS |
| 8 | + to − | 10.8 mm, `bus_mod_pos` to `lug_neg_inv_b` | ≥ 10 mm | PASS |
| 9 | Pack + and − to chassis | 7.6 mm, `bus_pack_pos` to `so_deck1`. `shunt_bar` is 2.3 mm from the fan, taken as a plastic frame | ≥ 7 mm | PASS |
| 10 | Series bars and cell studs to chassis | 6.2 and 5.0 mm; bars to end plates 7.3 mm | ≥ 7 mm | FAIL, MAJOR 2 |
| 11 | Pack copper to series bars | 11.6 mm | information | PASS |
| 12 | Mains to low voltage | 6.4 mm, `w_a1_ac_in` to `strap_main`. CN500's plug is 4.2 mm from a nylon BMS post, which is not live | ≥ 6 mm | PASS |
| 13 | Bare earth to mains parts | 6.0 mm, `lid_pe_barrel` to the inlet | ≥ 2.5 mm, in-house | PASS |
| 14 | 17 flat DXFs against STL sections | outlines and hole counts equal; largest area difference 15 mm² in 61,000 mm² (round-hole facets on `plate_rear`) | equal | PASS |
| 15 | 7 bent DXFs, my own fold | every hole rim within 0.006 mm; outlines within 0.02 mm apart from MINOR 4 | equal | PASS |
| 16 | Body tabs to plates | holes at y 0 and ±77.81, z 40.00, 187.84, 310.34 on both; plates Ø5.5, tabs Ø3.41 for M4 | in line | PASS |
| 17 | Lid to bodies | six skirt holes Ø4.5 on the six body nuts, 0.01 mm | in line | PASS |
| 18 | Clinch nuts and studs | nut holes 4.30 mm; FH-M4 holes 4.04 mm | 4.27 to 4.34; 4.04 mm | PASS |
| 19 | Copper joints and M3 / M4 tap holes | each bolt, stud and screw centred on its hole; tap holes 2.60 and 3.30 mm | in line | PASS |
| 20 | Decks, bay plate, floor, end plates, diffuser, brackets | every modelled screw or post on its hole | in line | PASS |
| 21 | Position C uses a second `bus_A` turned end for end | tap at x 74.96 mm, exact; round hole on the front cell | same as `bus_C.dxf` | PASS |
| 22 | Cell slots, all 1,680 cell orders, 0 to 0.2 mm loss per cell | pack bars need 1.0 mm, series bars 0.7 mm | ±2.5 and ±1.5 mm | PASS |
| 23 | Rear end plate, stack 291.4 mm | moves 0.6 mm rearward | deck slot 10 mm, floor slots 4 mm rearward | PASS |
| 24 | Studs 20 mm under deck 1 | tip z 214.02, deck underside 215.28: 1.26 mm; nearest screw head beside a stud is the foot screw in MAJOR 2 | no contact | PASS |
| 25 | Tap positions against the flex | 122 % of the limit in the round-hole model, project's best cell order | ≤ 100 % | FAIL, MINOR 1 |
| 26 | Wall and rear earth screws | 2.3 mm (M3 × 4, one ring) and 2.5 mm (M3 × 5, two rings) past ring and washer; tip 0.8 mm short of the wall's outer face | nut thread 2.27 mm | PASS |
| 27 | Front and lid earth studs | front stud ends 3.7 mm past its nut with two rings; lid stud 5.9 mm | full nut | PASS |
| 28 | Power joints | thread past the nut: node A 3.0, node B 8.5, foot 4.9, 2151 inverter 6.3, 2151 charger 8.1, strap top 5.1, 5191 4.5 mm | full nut | PASS |
| 29 | Node C, M4 × 6 | all 3.18 mm of copper threaded; tip 0.8 mm below it, in the bay plate's Ø5 hole | no bottoming | PASS |
| 30 | Sockets, straight down, Ø18 for M8, Ø14.5 for M6 | 1.0 mm or more to every part fitted by then | clear | PASS |
| 31 | Side tools (fan, tab, wall screws) and full insertion sweeps | read in the project's log only; I checked just the wall band in plan | – | NOT CHECKED |
| 32 | STEP file against the STLs | not opened | – | NOT CHECKED |
| 33 | Real PN18 and PN10 sleeve diameters | not dimensioned on the drawings, by the project's notes | – | NOT CHECKED |
| 34 | Clamped stack length | unknown until assembly | – | NOT CHECKED |

**Footprint (item 5 of the brief): PASS with the project's exemptions.** The rule's box is x ±156, y ±79 mm: the end plates, not the cells (the cells are x −144.9 to 147.7, y ±65.2). Besides the two reported mains and charger leads, these also lie outside it: LED board, its plug and diffuser, fan, flex tail, earth rings and leads, H2b lead, LED lead, shell screws and side bumpers. All sit in the wall gap or in the front and rear zones that the check exempts by name.

# First-round findings in this scope: is the fix in the files?
I read these after my own findings were fixed in writing.

| Finding | In the files? |
|---|---|
| cutparts BLOCKER 1, body A floor tabs 11.25 mm short | Yes: my fold puts both holes at z 40.00 mm |
| fit MAJOR 1, film over the vents | Yes: windows are 22 × 24 mm |
| fit MAJOR 2, charger bracket height | Yes: slot 3.4 × 7.4 mm |
| fit MAJOR 3, inverter spacers | Yes in the model and README (four 3 mm spacers); quantities not re-counted |
| fit MAJOR 4, deck height | Yes: 22 mm standoffs and 0.2 mm shims in the README |
| fit MAJOR 5, tools | Not checked here |
| fit MINOR 4, rod length | Yes: 324.5 mm |
| fit MINOR 8, `bus_A` to the end plate | Gap is 7.3 mm as modelled. That review did not mention the standoff, which is closer |
| wires2, slack of the wall earth leads "not checked" | The project's log now covers it (MINOR 5). The sleeves' gap to the decks was not covered: MAJOR 1 |

# Not verified, and what would settle it
- Sleeve size of the PN18 rings: measure one with a caliper before step 0.
- Whether nylon foot screws hold the charger: a load calculation, or skip it if Chris accepts the gap.
- Clamped stack length: the end-plate spacing the README already records at step 0c.
- STEP file: open it and compare its part positions with the STLs.
- SendCutSend's cart contents and uploaded copies: outside this review. I compared the repo's files, not the uploads.

---
## What was done with it (main-battery, 24 Dec)
- **MAJOR 1:** fixed in the plates. Bare rings need another crimper (Panduit CT-200 / CAD 125), so the insulated PN18-6R-C stay. Deck 1 loses 2 mm at three edge corners, the bay plate loses the 6 mm strip beside the AR ring. New check in `cad/assembly_v17.py`: at least 0.5 mm between every ring sleeve and every part lowered past it, with a positive control (the old deck must fail).
- **MAJOR 2:** fixed, not waived. `bus_A` has a 4 mm corner cut (8.1 mm to the standoff, was 6.2); the charger bracket's foot has a 3.4 × 9.4 mm cross slot and the front foot screw sits 3 mm forward (7.7 mm to a 20 mm stud, was 5.0). Studs are drawn 20 mm long, and `clearance_v17.py` tests series bars and studs to chassis at 7 mm.
- **MINOR 1, 2, 3:** README step 0c and `docs/cells.md`. **MINOR 4:** no action. **MINOR 5:** cable sheet C17 already says 125 −0/+5.

---
# Re-check of the four changed cut files, 24 December, 04:35 Vancouver (master at cb1cccc8, change in eb503a17)

**Verdict: PASS for all four. Swap `deck1`, `g10_bay`, `bus_A` and `chg_bracket` in the cart. Both MAJOR findings are closed in the model. No new BLOCKER or MAJOR; 2 new MINOR. This section replaces the verdict, rows 5, 10 and 24, and both MAJOR findings above.**

Measured from the DXFs and STLs with my own scripts.

| Part | DXF against STL | What changed | Judgement |
|---|---|---|---|
| `deck1` | area difference 0.16 mm², 15 of 15 holes | 2 mm off three edges: −y for x −156 to −119, +y for x −156 to −123 and 131 to 156; front foot hole from x 29.05 to 32.05 | PASS, MINOR A |
| `g10_bay` | 0.75 mm², 13 of 13 | the strip x −150 to −111, y −79 to −73 is gone; the edge now runs up x −111 to y −46. The strip was fixed at one end only, so it carried nothing. Smallest strip still 1.75 mm, as before | PASS |
| `bus_A` | 0.12 mm², 5 of 5 | 4 × 4 mm corner off at the rear, +y side. The cut is 11.5 mm from the edge of the round hole; the smallest web is still 3.70 mm at the tap | PASS |
| `chg_bracket` | my fold: 0.001 mm | foot hole is now a 3.4 × 9.4 mm slot, centred, so both brackets stay the same part. 2.30 mm left at each end, same as the upright slot; 8.0 mm to the bend line. Screw and nut 3 mm off centre stay on the foot | PASS |

- **Other files:** 23 old, 23 new. 18 are identical entity by entity to 0.001 mm. The fifth changed file is `bus_C`, which isn't ordered; its cut corner is where the turned-over `bus_A` puts it.
- **SendCutSend minimums:** the parts are above the published minimum sizes (G10 1 × 2 in; copper .125 and 5052 .063 0.25 × 0.375 in; read today). I couldn't read the per-material web figures; the G10 ones below come from the earlier review in the repo.

## MAJOR 1: CLOSED
Gap in plan between ring sleeve and lowered part, centred. Subtract up to 0.45 mm for the module off to one side:

| Part lowered | Gap |
|---|---|
| Deck 1 past AR, BR, BF | 2.02 mm |
| Bay plate past AR | no longer near it |
| Shunt bar and board past AR | 2.52 mm |
| Front end plate past BF | 1.63 mm; 1.36 mm with the module 0.45 mm toward the ring |

**The 0.67 mm in the log is pessimistic:** that check puts a square box round a sleeve that lies at 45°. The gap depends on the ring's angle, though (MINOR B).

## MAJOR 2: CLOSED
| Pair | Now | Rule |
|---|---|---|
| `bus_A` to the rear deck-1 standoff | 8.1 mm | ≥ 7 mm |
| `bus_A`, `bus_C` to the end plates (smallest) | 7.3 mm | ≥ 7 mm |
| 20 mm cell stud to the front foot screw | 7.7 mm | ≥ 7 mm |
| 20 mm cell stud to the charger case and bracket, straight up | 7.6 mm | ≥ 7 mm |
| Pack + and − to chassis (`bus_pack_pos` to standoff) | 7.6 mm | ≥ 7 mm |
| + to − | 10.8 mm | ≥ 10 mm |

The 7.7 mm needs the front foot screw at the forward end of its slot. The deck hole sets that, and README step 2 says it.

## New findings
**MINOR A. `deck1` now has a 4.0 mm wide strip, about 26 mm long, beside the pack − cut-out. Width CONFIRMED; effect on the order PLAUSIBLE.** It is at x −144.6 to −119, y −77 to −73, and was 6.0 mm. The earlier review quotes SendCutSend's minimum bridge for .250 G10 as 6.35 mm and hole to edge as 1.905 mm, and doesn't know which applies here. The old strip was also under 6.35 mm, and 1.92 mm strips were already in this part. Strength is fine: 75 N on it gives about 70 MPa by hand calculation. Fix: none needed in the file. When the new `deck1` is uploaded, look for a bridge warning.

**MINOR B. The front end plate's gap past the BF ring depends on the angle the ring is fitted at. CONFIRMED by geometry.** The model has the sleeve pointing down and forward at 45°. With the module 0.45 mm toward the ring and the longest sleeve in Panduit's tolerance, the gap is 1.4 mm at 45°, 0.6 mm at 40° and 2.3 mm at 50°. If the sleeve's mouth were also 0.7 mm larger in radius than scaled: 0.8, 0.03 and 1.7 mm. I found no angle for this ring in the README. Fix, two phrases and no part: step 0, "BF sleeve down and forward, 45° or a little steeper"; step 1, "keep the module toward the −y wall while lowering". The −y side has no ring in the end plates' path.

## Anything the changes broke
Nothing found. I measured the changed parts, the foot screws and the 20 mm studs against every part within 2 mm: no overlap. Stud tips clear deck 1 by 1.25 mm. The front foot nut is tightened on the bench before the bay plate covers it. The README's text on the cut corner, the turned bar and the foot screw matches the files.

**Not checked:** the STEP file's contents, the new files as uploaded to the cart, and the real sleeve size.

## What was done with the re-check (main-battery, 24 Dec)
- **All four files PASS:** the old four came out of the SendCutSend cart; read back after a reload: 22 lines, USD 1,874.49, no warnings.
- **MINOR A** (4.0 mm strip on `deck1`): SendCutSend showed no bridge warning for the uploaded file. Its public pages give no bridge figure for .250 G10 that I could read, so ⚠️ it could still ask at its own file check.
- **MINOR B** (BF ring angle): README step 0 now gives the sleeve angle for all three wall rings (45° or a little steeper), and the lowering step says to keep the module toward the −y wall.
