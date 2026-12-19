# Design review, pass 2 (2026-11-30, main-battery-review)

Basis: master 7487850 (iteration 2, D48). Read-only: code, DXFs, STLs (cad/out_tower17/stl, 224 files), harness17_paths.json, harness17_ties.json, the four check outputs. No CAD builds, no check re-runs, no FE.
- `git pull` not run: the clone is shared. `git fetch` showed it level with origin/master.
- Renders: only `v17b_01_hero` was new (16:07) when I wrote this. The other nine are iteration 1, so **iteration 2's inside views are not reviewed for looks**.
- BMS rev B is unrouted (pcb STATUS: 286 unconnected), so pass-1 §4 can't be closed.
- "est." = mine. Coordinates pack mm.
- Outside source read today: Sensata GV14 datasheet p. 3, upright mount (https://assets.rs-online.com/v1678788940/Datasheets/4a0bae0e7fd498f7fa40bdf0da3a02c0.pdf).

**My own miss in pass 1:** finding 5 told you to turn the GV14 90° without reading its drawing. I listed coil exit and flange ears as risks and didn't check them. The modelled contactor was already wrong before that (N1). I also missed that the feet sit on the rounded corner.

## 1. Verdict
Iteration 2 is better: 23 fewer pieces, a board that is really screwed down, a rear that really moves. It is **not ready to show or order**: the contactor as modelled is not the part you can buy, the G10 thickness you priced doesn't close the box, and the deck-2 DXF has tie holes cut through its edge. All three pass every script.

## 2. Pass-1 findings: status
| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | Rear float | **Fixed, with a cost** | MID_K 19 → tabs z 182.8–192.8; rods z 51.2/157.2 → rear nut flats z ≥ 46.2 vs tab top 45; new 2.8 mm check in clearance_v17. Cost: N5 |
| 2 | − strap takes the growth | **Not addressed** | No FE, not in README open items or D48. The float fix makes it worse: the module now really moves 2.8 mm |
| 3 | BMS not fastened | **Fixed** | Screws enter the 45 mm posts 6 mm at both ends (`bms()`). Cost: N6, N7 |
| 4 | Wires tied to nothing | **Partly** | 20 ties in CAD and in the checks; lid nibs gone. Only the 3 shelf ties touch structure. No tie at all on P2, P4, P1a, B+, LOAD+, coax, NTC, fan, chassis, A2 alone; none of the 3 ATM holders is held |
| 5 | + path, neck | **Neck fixed; path partly** | No re-entrant corner left. Path ≈ 378 mm (was ≈ 434), still 7 joints (C1: 203, 5). But N1 |
| 6 | Three decks | **Partly** | Bridge gone. (a) tried, inverter screw heads foul the charger: fair, documented. (b) (c) (d) untouched; bay still floats 25 mm; posts still share no rows |
| 7 | End plates < EVE | **Not fixed, slightly worse** | Listed as not adopted. Rods ±54.4 → ±51.5: bow ≈ 0.13 mm by your own sweep; module-mounting §5 still prints 0.112 |
| 8 | Connector edges | **Mostly fixed** | B+ 336→176, LOAD+ 237→149, button 227→94, H1 132→93, NTC 126→46; GND 154→293, LED 126→177. All routes 3,542→3,167 mm. LED/GV14 crossing gone |
| 9 | Feet | **Partly** | Trim can't peel off, but it is in the wrong place: N8 |
| 10 | Cheeks | **Deleted, replaced by nothing** | N4 |
| 11 | H5, J9 | Not done | Needs Chris; fair |
| 12 | Cooling | **Improved** | Ø6.1, 6.8 of 10.8 CFM, 17.3 K mixed, 45 K front-only |
| Looks | red slivers, fan grid, button, inlet/outlet line, honest pixels, dark pipe | **Fixed** | PANEL_Y 81.8; fan screws on nodes; button y −47; x 141; hero shows the checkerboard |

## 3. New or newly found problems, ranked

### N1. The modelled contactor is not a GV141BAX. BLOCKER (verified on the datasheet)
| Feature | Sensata p. 3 | `bay17.contactor()` |
|---|---|---|
| Flange direction | **parallel to the A1–A2 axis** | fixed at 45°, unchanged by the 90° turn |
| Flange thickness | 12.7 | 6.0 |
| Between the studs | **barrier ≈ 32 × 6.8 mm at the base (scaled), rising 16.8 mm past the stud seat** | none; no slot in `bay_plate()` |
| Coil leads | cap rim, 90° from A1–A2 | still the −x face, which is now the terminal axis |

- Terminals along x (as built): ears reach x **85.8…166.3**, z 296–308.7. Hits the LED board (back face x 162.9), leaves the footprint by 10 mm, and the rear ear meets `fuseholder_load` (x 84–94) and sits over the inverter-fuse lift-out (fuse to ≈ x 85).
- Iteration 1 (terminals along y): ears to y −87.2, wall at −85.4. It never fitted either.
- The barrier lands on the G10 in any orientation: **the contactor cannot seat.** With A1 at +x the leads leave at −y (signal-wiring §5: A1 at −x gives +y), so w_h3_coil is routed from the wrong face.
- Origin: converters.md:185, "the flange turns diagonal". Flange and terminals are one body, so the *whole contactor* must turn diagonal.
- **Fix:** rotate the real part 45°: A1 (135.4, −37.6), A2 (116.6, −56.4). The ears then fall where the model already has them (x 96–156, y −77…−17), and A1 is nearer the strap foot. Rail widens or shifts to y ≈ −56 at its end. Slot the plate ≈ 34 × 8 mm on the other diagonal. Coil leads exit toward (+x, −y). Model 12.7 mm ears and re-run everything.
- Keep A1(+) → A2(−) on the supply side (datasheet p. 6 note).

### N2. The G10 you priced doesn't fit. BLOCKER (verified)
- bom.md prices deck 1, deck 2 and bay at **.187** because .125 was out of stock. Z_D1 and Z_D2 each grow 1.575 mm, so the BMS connectors go from z 336.7 to **339.85; the lid inside is 337.7. 2.15 mm of interference.** The earlier note (".125 only") was deleted with the bridge.
- Fix: confirm .125 stock now, or design to .187 (45 mm posts, lid +3.2 mm).

### N3. Deck 2 tie holes break out of the edge. BLOCKER for the order (verified in the DXF)
- `tie_holes()` y −31.6, r 1.6 → −33.2; shelf edge −33.0. `deck2.dxf` has three arcs (299°→601°) instead of circles: each hole opens through a 1.54 mm slit with knife edges. Same as your own trap T5. DFM_report.txt doesn't look at G10 holes.
- Fix: shelf to y −35.5 (but SB175 housing starts y −34.3 at x −60…−4: 1.3 mm now, so notch there) or move the hole row to −29.5. Add a hole-to-edge check to `flats17.py`.
- Related: deck 2 outline has a 1 mm sliver point at (109, −21.5)→(108, −21.5).

### N4. SB175 is held by its contact latches only. REDESIGN (verified)
- D48 and README say "its own flange screws" react the plug. **The CAD has no such screws**; `sb175()` even deleted the housing's two factory holes. Housing bottom floats 10.2 mm over the copper. Only two ¼-20 studs exist.
- Every plug or pull, and any side pull on the cable, goes through contact latch → stud → G10 → 5 nylon M4.
- Cheapest fix: screw the housing through its own two holes to one bent 5052 bracket or a tabbed G10 piece on the plate (2–3 pieces), or prove the latch and standoffs from Anderson's data. Don't claim screws.

### N5. Rear rod nuts have 0.2 mm of thread past them and no lock. MAJOR (verified)
- Rod end −161.09, nut face −160.89 (5.0 thick). An M6 ISO 4032 nut may be 5.2 mm, i.e. rod end flush or below. Rear nuts are plain; M6 in your own requirements asks for a positive lock, front only has nyloc.
- Fix options: rear plate 2 mm further out; or ≥ 1 mm of thread and a locking nut, which costs float (≈ 2.0 mm, under M7's 2.5). State the trade; ISO 10511 thin nuts won't carry 30 kN (≈ 10 kN est.).

### N6. 1.0 mm under the lid is not a margin. MAJOR (est.)
- The stack to the connectors is rails, standoffs, 2 G10 plates (±10 % ≈ ±0.6 mm together), 50 mm post + washer, 45 mm post, PCB. Lid is 1.6 mm over 135 mm: ≈ **85 N at the centre deflects it 1 mm** (plate formula, simply supported). A hand leaning on the lid presses on plastic connector housings.
- Net of removing the bridge: −13 pieces, −88 g G10, but lid **+4.7 mm**, outer height 405.8 → 410.5, +0.27 L, ≈ +29 g shell, +10 g PCB, SB175 proud of the lid 8.2 → **3.5 mm**. Mass still net negative (≈ −70 g with the cheeks).
- 45 mm comes from the 7 mm copper-to-chassis rule (tails 8.2 mm over the inverter case). Put pack-potential pins past the inverter ends (x > 100 or < −86; J3 is nearly there) and 40 mm posts give the 5 mm back.
- ⚠️ Check the SB175 mating depth against a 3.5 mm stand-out: not checked by me.

### N7. Board on 4 posts, one corner free. MAJOR
- Posts (−100, −16.5), (105, 7), (−100, 40), (105, 40). The front −y corner overhangs 27 mm past (105, 7), and that corner carries J3 (2×3) and J4, the stiffest plugs. 39 Hz and 4 mm at 10 N are your numbers; deck 1 was rejected at 24 Hz and fixed to 81.
- Cheapest fix: one adhesive rubber bumper on the inverter top, mid-span (1 piece).

### N8. Trim feet sit on the rounded corner. MINOR, visible in the new hero
- Leg flat is |y| 55–68.3; trim is 69–81. Plate bottom is 0.85 mm higher at y 75 and **3.2 mm at y 81**, so the straight trim bears on its inner edge only, and in the hero it sticks out past the corner radius. Move yc 75 → 61.6 (a 12 mm trim fits the 13.3 mm flat).

### N9. Fan screws and tap. MINOR, order-affecting (verified)
- `plate_rear.dxf` has four **Ø2.9** holes; an M3 tap drill is 2.5. All other taps (M4 3.3, end-plate M3 2.5) are right. Ordered as drawn: almost no thread.
- README says M3 × 25. 20 mm fan + 3.175 plate = 23.2: a 25 mm screw pokes **1.8 mm out of the rear face**. CAD models 22.98, not a standard length. Use × 25 with a 2 mm washer/spacer, or × 22 if your supplier has it. The M3s have no lock.

### N10. In-bar hole too close to its edge. MINOR (verified)
- Bar x 133.3–152, T1 at 139.35: 1.75 mm of copper to the −x edge (3.175 plate), and 2 mm of the terminal pad misses the bar. Superseded by N1; widen to x ≈ 129 if the 90° layout stays.

### N11. Wires too tight. MINOR to MAJOR
Minimum radius / OD from harness17_paths.json (2 mm sampling; rule ≥ 3): LED 0.7, A2 0.9, P2 1.0, P1b 1.3, LOAD+ b 1.3, NTC 1.3, P3 1.4, A1 1.5, P1a 1.6, coil 1.6, P4 1.8. **18 of 27 runs are under 3.** README lists two. All five 10 AWG and both mains cables are in the list.

### N12. GND lead 293 mm. NOTE
18 AWG ≈ 6 mΩ; 5.2 A coil pick-up shifts board ground ≈ 32 mV from node A for 75 ms. VC0 is separate, so cell readings should survive; the flex's two GND pins are a parallel path (≈ 2 % of the current, est.). Check the BQ during pick-up at bring-up, or accept it in writing.

### N13. Can a hand reach the shelf ties?
Partly. The ties loop through y −24.0 / −31.6 between the inverter side (y −21.5) and the SB175 (from y −34.3). The x −46 tie is beside the SB175 with ≈ 13 mm between housing and inverter: pliers only. The x −96 and x 4 ties are in the open. Thread all three before deck 2 goes in (bench) and cinch later; assembly_v17 does **not** check it: `tie_` is in both NOSWEEP and ALLOW.

## 4. Next cuts, ranked
Iteration 2 fastener pieces ≈ **189** (209 − 12 BMS − 4 cheek − 4 fan nuts). Non-fastener parts also −1 bridge, −2 cheeks.
| # | Cut | Removed | Trade |
|---|---|---|---|
| 1 | H5 fuse → resistor at pin 30 | holder, fuse (2) | Chris OK |
| 2 | J9 + probe + 46 mm lead | connector, plug, probe | Chris OK; TH1301 must leave the ESP32 |
| 3 | J210 for one chassis wire: ring lug under a plated BMS hole, if a post can carry it | header, plug | posts are insulated by deck 2, so safe; pcb change |
| 4 | 40 mm posts + pack pins past the inverter | 0 parts, ≈ 5 mm lid, ≈ 30 g | pcb placement |
| 5 | Mid support (−70, −57.5) | 3 | 81 → 48 Hz (your sim) |
| 6 | Bay standoff (95, −25) if the plate is stiff enough | 3 | after SB175 load check |
| 7 | Deck-2 washers: real 52 mm stack or shifted inverter screws | 4 | heads foul the charger at 50 |
| 8 | Deck 1 cut away under the strip | ≈ 100 g, ≈ [SCS price] (est.) | FE of the free edge; nut shield |
| 9 | Tray floor windows | ≈ 130 g (est.) | Mylar over a seam |
| 10 | Riser inboard → no rail notch | 0 parts, stiffer rails | shunt, bay standoff |
| 11 | Bay plate (lid ≈ 22 mm down) | 16, [SCS price] | needs a new place for the BMS |

**Show at Tesla:** the cassette (one tray doing three jobs, FE checked against a cantilever), the exact-constraint story now that it is true, the top-down assembly and fuse lift-out scripts, the losing-options record, SOC pixels that match the render.
**Would embarrass:** a contactor that can't seat (N1), "flange screws" that don't exist (N4), a priced thickness that hits the lid (N2), holes through an edge (N3), the un-run − strap FE, 4.0 mm board deflection at 10 N, 27 kg on trim that misses the flat.
**The pattern:** N1, N3, N4, N9 all pass every check because the checks test the model, not the part or the DXF. Add: datasheet-dimension asserts for purchased parts, hole-to-edge in `flats17`, tap-drill table, thread-engagement check.

## 5. Looks (hero only; inside renders not seen)
- Honest checkerboard, dark pipe: good. The text is now hard to read: half the pixels are gone and the letters are 5 rows tall. At this angle it is texture, not "WE WILL WIN". Fewer, bigger letters or lit letters on a dark field.
- Trim blocks stick out past the corner radius (N8).
- Outlet and inlet hide under the front handle; a plug blocks it.
- SB175 lower than before: cleaner.

## 6. Don't touch
Everything in pass-1 §6, plus: the 2.8 mm float check, ties in CAD and in the interference check, B+/LOAD+ on J203 at the front, straight rail idea (after N1), Ø6.1 fan holes, the documented losing options in D48.

## 7. Still false or stale
| Where | Claim | Reality |
|---|---|---|
| README, D48 | SB175 held by its flange screws | no screws in CAD (N4) |
| README "What changed" | SB175 face 8.2 mm above the lid | 342.78 − 339.3 = 3.5 |
| README fan rows | 4 M3 × 25 into taps, flush | 1.8 mm proud; Ø2.9 holes (N9) |
| README "Checks" heading | PASS, D47 | these are D48 results |
| README Deviations | inlet (144, 0), outlet (138, 42) | both x 141 |
| README tight wires | P2 and LED | 18 of 27 under 3 × OD (N11) |
| README header | D40–D44 | D45–D48 exist |
| README copper | "re-measure net at T1" | 10.1 mm net at T1, 1.75 edge (N10) |
| README / D48 | open items | − strap growth (pass-1 #2) missing |
| converters.md:185 | flange turns diagonal in the inverted mount | flange is parallel to the terminals; the whole part must turn |
| bay17 docstring | A1 at −y, A2 at +y; GV14 (126, −49) | turned; (126, −47) |
| c1_power_module | studs ≈ 12.7 long | 12.7 is the flange thickness; stud/barrier top 72.5 − 55.7 = 16.8 |
| module-mounting §5 | bow 0.112 mm | rods moved to ±51.5: ≈ 0.13 (same doc §5 sweep) |
| module-mounting / taste dossier | rods at 0.207 h | 51.5 / 195.5 → 0.237 h from the cell ends |
| tower17 comments | `H` "334.6", ROD/`Z_P1 + 89.8`, TIE_SLOTS_D1, G10_FLOOR/FRAME | stale or dead |
| budget.md | SCS table, header | pre-cassette, pre-D48; total adds [SCS price], "now [SCS price]" in brackets |
| budget.md | BMS $787.70 | rev A price for a +34 % rev B; flagged |
| bom.md | .187 "check before ordering" | hits the lid (N2); say so |
| spec/interface.md §3 | box: z 333, 348.1 × 190 × 405.8 | z 337.7, 347.7 × 190 × 410.5 |
| harnesses.md | §3 and §3a tables, "J3 (1×4) at x −88.5" | old; §3b regenerated and matches the paths, but the GV14 coil row (108) starts at the wrong face (N1) |
| spec/interface.md §4 Height | THT tails clear the case by ≈ 10 mm | 321.3 − 2.76 − 310.3 = 8.2 |
| structure.md §2a | 2.8 mm float | correct; add the N5 nut caveat |
