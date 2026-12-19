# Design review, pass 1 (2026-11-30, main-battery-review)

Basis: v17-option-d as committed around f094b6f (render_blender.py had uncommitted edits), BMS board file copied from lanes/pcb/bms/hw/bms.kicad_pcb.
Read-only. No CAD builds, no check scripts re-run, no FE. Coordinates are pack mm (x front, y, z up) unless "board" is said.
- **Verified** = computed from the code or board file.
- **est.** = my estimate (hand calc, mass from flats, scaled price).
- **Not checked:** impedance, EMI, board thermals, datasheets of purchased parts, live SCS stock and prices, real ring-terminal and lug sizes.

Corrections to the version sent earlier in chat:
- The 72 stacked-deck fastener pieces include the fan's 8: it is 64 without the fan.
- Deleting the BMS bridge lowers the stack ≈ 1.9 mm, not "several mm" (THT tails need 2.76 mm over the inverter).
- The 203 mm (C1) vs 434 mm (v17) + path figures may not use identical end points; my breakdown is in finding 5.

## 1. Verdict
The cassette module and the red shell could be shown at Tesla today. The lid-off view could not: three stacked G10 levels, wiring that nothing holds, a 434 mm + path, and four claims that fall to the first measurement (the 3 mm rear float, the BMS board's screws, the 4.4 A/mm² neck claim, the feet).

## 2. Top 12 findings, ranked by embarrassment

### 1. "The rear floats 3 mm for swelling" is false: about 0.96 mm. REDESIGN (verified from code)
- Upper rear rod tips: x = −(STACK_L/2 + 5.5) = −161.39, y ±72 (r 3, so 69–75), z 157.0 (`tower17.rods()`, ROD_Z).
- Rear wall tab at MID_K = 15: z 156.7 ± 5 (151.7–161.7), |y| 72.81–85.4, inner face x −162.35 (`body_half()`: XR + T). Gap 0.96 mm on both ±y sides.
- Lower rear rods: the tip itself misses the k = 0 tab (z 35–45) by 0.3 mm, but the nut (AF 10, corner at z 42.5, outer face x −160.9) overlaps it and hits after 1.45 mm.
- Requirement M7 allows ≤ 2.5 mm of end-of-life growth. module-mounting.md §4 and structure.md §2a both promise 3 mm. The slots give 3 mm; the shell doesn't.
- **Change:** MID_K 15 → 19 (z 187.8, clear of the rods); trim the two lower rear tabs in z to below 42 or use thin rear nuts; add a 3 mm rearward sweep of the module to `run_tower17.py` so this can't come back.
- Saves: 0 pieces, $0. Risk: low. Check the diffuser / LED-board notches (they follow SCREW_YZ) and the visible screw row on both plates.

### 2. Cell growth is pushed into the rear − strap. REDESIGN (est., hand calc)
- The module front is the datum, so cells 1–2 move rearward. The pack − strap is bolted to them, and its other end (shunt node A) sits on the bay plate, on deck 1, which is fixed at the front.
- Riser 37 mm high, 22.5 × 3.175 mm. Elastic force at 2.5 mm, both ends rigid: 12EI/L³·δ ≈ 4 kN, so it yields first. Plastic: Mp ≈ 14 N·m (H02 copper, 250 MPa), F ≈ 2Mp/L ≈ 0.77 kN. Soft copper is roughly a third of that.
- EVE limit M5: ≤ 700 N axial, ≤ 6 N·m at a pole. Nylon standoffs, the G10 and the bolted joints relieve an unknown part of it.
- The front strap (cells 7–8) sees almost no movement. Series bars span 4 cells (≈ 1.2 mm of growth each) and are also rigid; same question, smaller.
- **Change:** FE the − strap at 1.0 and 2.5 mm. If it fails: laminated or braided − riser, or carry the rear bay end on the rear end plate so shunt and cells move together (SB175 − rail then takes the motion).
- Saves 0. Risk: medium.

### 3. The BMS board is not fastened to anything. DELETE the bridge (verified from code)
- `tower17.py:920–922`. Standoff: Z_BRT … Z_BRT+1.0. Top screw shank: Z_BRT+1.6 … Z_BRT+2.6, i.e. entirely inside the 1.6 mm PCB. Zero thread engagement. Bottom screw reaches Z_BRT+1.4. The two screws don't meet.
- Bottom head underside z 310.4 vs inverter top 310.3: 0.1 mm clearance.
- `assembly_v17.py` passes it: it checks access, not thread engagement.
- **Change:** the PCB becomes its own bridge. Extend the outline to the existing posts (x −109…105, y −19…40), with a notch in the +x edge so J204/J205 plugs still mate. Bare 1.6 mm FR4 over 214 mm: first mode ≈ 38 Hz est. → use 2.4 mm FR4 or one adhesive bumper on the inverter top.
- Saves: bridge + 4 one-mm spacers + 8 screws = **−13 pieces, ≈ −88 g, −[SCS price]** est., ≈ 1.9 mm of height, and the ".125 only, out of stock at SCS" trap.
- Risk: PCB re-outline; B26 limited +x for harness room, so the tongues must be bare board. Interim fix if not done: M3 through-screw with a thin nut, or M3 tapped G10.

### 4. Nothing ties any wire to the structure. REDESIGN (verified)
- `TIE_SLOTS_D1 = []` in tower17 (dead code); README: "No cable ties or clips modelled". Ties exist only in `render_blender.py`, wire to wire.
- The three Eaton ATM holders (39.6 × 10 × 15 mm) hang on 18–22 AWG: B+ (96–136, −24, 321) above the contactor; LOAD+ (−46…−6, −27, 318); AC sense (−130…−90, 72, 320).
- This is the loose wire from his "It Must Be Beautiful" post.
- **Two LED-wire tie nibs go through the lid** in `v17b_02_rear.jpg` (black dots near the inlet): (102.7, −13.7) and (137.8, −46.7), nib top z 335.3 and 335.7; lid is z 333.0–334.6.
- **Change:** tie slots in deck 1, deck 2 and bay-plate edges (free laser cuts); put ties in CAD and in the interference and under-lid checks; clip each holder to a slot; first tie ≤ 25 mm from each connector.
- Saves 0. Risk: none. Must do.

### 5. The + path is ≈ 434 mm with 7 bolted joints; C1 had 203 mm and 5. REDESIGN (est. lengths, verified geometry)
- Breakdown: riser 37, flange 20, fuse block 34, strap across 21, strap back 30, drop 28, foot 13, in-bar 69, contactor 27, rail 155.
- Joints after the cell terminals: flange–5191, block–MRBF, MRBF–strap, strap foot–in-bar, in-bar–A1, A2–rail, rail–SB175.
- Copper alone ≈ 0.15 mΩ est., joints 7 × ≈ 20 µΩ ⚠️ ≈ 0.14 mΩ: ≈ 9 W at 175 A.
- **The README copper table misses the narrowest neck.** `bay17.py:66`: the + rail's two boxes meet between re-entrant corners (104, −35) and (112, −45): **12.8 mm wide, 40.7 mm², 4.3 A/mm² at 175 A, 5.2 at 210 A, 12.3 at 500 A.** README claims "+ rail elsewhere 64 mm², 2.8/3.3" and "nothing here is above 4.4".
- **Change:** rotate the GV14 90°. A2 at (112.65, −49), A1 at (139.35, −49). Rail centreline y −49 (2151 moves −4 mm, away from the inverter). Rail and in-bar become plain rectangles: no dogleg, no neck, no wrap round the contactor.
- Saves ≈ 45 mm of 175 A copper, ≈ 20 g, a few $. Cheaper alternative: a fillet or wider overlap at the corner (no path gain). Risk: coil-lead exit side, diagonal flange ears against deck 2's bump, SB175 alignment, A1 nut access under the plate. **Not checked:** GV14 main-contact polarity (rotation by 90° keeps A1/A2 roles, so it shouldn't matter).

### 6. Three decks to hold two converters and one PCB. MERGE (counts verified, masses est.)
- Deck 1 290 g, deck 2 153, bay plate 105, bridge 88, cheeks 29 = **≈ 665 g; [SCS prices]** of G10. 64 fastener pieces (72 with the fan).
- The bay plate floats 25 mm over deck 1: dead space in `v17b_04`.
- Deck-2 posts are 51.5 mm = "50 + 1.5 washer". Post positions share no rows: deck-2 posts (−150, −15), (−150, 38), (104.5, −20), (115, 74); bay (−135, −27), (−55, −72), (40, −72), (90, −73), (95, −25); bridge (−109, −19), (−109, 40), (105, −12), (105, 40); mids (−70, −57.5), (45, −57.5), (70, 57.5). README already says deck 2 has ≈ 90 mm unsupported at the rear +y corner.
- **Changes:**
  - (a) Make the gap exactly 50 mm (charger clearance 2.5 → 1.0 mm; check heat): −4 washers, −1.5 mm of lid.
  - (b) Cut deck 1 away under the strip; stand the bay plate on long standoffs from end plates and rails: ≈ −100 g, ≈ −10 pieces, ≈ −[SCS price] (all est.). Needs FE of deck 1's free −y edge, and something must still shield the −y cell terminals from a dropped nut (the bay plate would).
  - (c) Study, not a proposal yet: BMS off the top of the stack → lid ≈ 22 mm lower → the SB175 copper plane drops close to deck 1 and the bay plate goes (−16 pieces, [SCS price] −105 g). No place for the 160 × 65 board was found in this review.
  - (d) Put all posts on two or three shared rows.
- Risk: (a) low, (b) medium, (c) high.

### 7. The end plates miss the EVE rule they cite. Thicken (verified numbers, est. scaling)
- M3: splints ≥ 8 mm and ≤ 0.1 mm. Plates are 7.950 mm (.313") and bow 0.112 mm. At 30 kN, 399 MPa vs 276.
- .375" (9.525 mm): bow ≈ 0.065 mm (t³), EOL ≈ 278 MPa (t²; still just over 276).
- Cost: +≈ 133 g each, +3.15 mm length, ≈ +[SCS price]. ⚠️ SCS stock not checked. Risk: length chain, rod lengths, T-slot geometry.
- Otherwise say plainly that the EVE splint numbers are missed by 0.6 % and 12 % and why that is acceptable.

### 8. The harness starts from the wrong board edges. REDESIGN (routes verified, proposals est.)
| Run | Now | Proposed |
|---|---|---|
| B+ tap (143, −10) → J203 at x −72 | 336 mm | J203 at x ≈ 18 on −y: ≈ 190 |
| LOAD+ tap (71, −45) → J203 | 237 mm | ≈ 90 |
| GND node A (−134, −59) → J203 | 154 mm | ≈ 210 |
| GV14 (exit ≈ (96, −49)) from J204 at y 24.5, LED header (160, −60) from J205 at y −0.5 | the two cross (`v17b_05`) | swap J204 and J205: no crossing |
| Button (−120, −52) → J208 on +y | 227 mm | −x edge: ≈ 60 |
| Shunt (−107, −37) → J202 on −x | 132 mm loop out to x −136 | −y edge at x ≈ −90 (allowed, < −62): ≈ 60 |
- Total ≈ −0.5 m, one crossing gone. Fits between SB175 (ends x −4.2) and the 2151 charger fuse (starts ≈ x 32); R911 must move. Re-check fuse lift-out.
- Risk: BMS re-place and re-route; do it in the same spin as finding 3.

### 9. 27 kg on four stick-on dots. REDESIGN (verified)
- `feet()`: Ø8 × 2 mm cylinders under a 3.175 mm plate edge. No fastener, no seat; 2.4 mm overhang each side.
- **Change:** push-on rubber edge trim (catalog) on the four legs. 4 pieces → 4 pieces. Risk: none. Structure.md's drop case assumes the legs carry load, so the foot matters.

### 10. The SB175 cheeks are attached to nothing. DELETE or make real (verified)
- `bay17.bay_plate()`: no slot, tab or hole for them. They stand on the plate and are bolted only to the housing. They carry push-in; pull-out still goes through the two ¼-20 studs, so "plug load path through G10 cheeks" is half true.
- **Change:** if the studs and standoffs take plug force both ways, delete: −2 cheeks, −2 bolts, −2 nuts (6 pieces), ≈ −29 g, −[SCS price]. Otherwise tabs through slots in the bay plate. Plug force and nylon standoff strength are unproven either way (README lists the latter).

### 11. Redundant sense parts. DELETE (needs Chris: he approved both functions)
- **H5 AC sense:** third ATM holder + 1 A fuse protects a µA divider. Put the first 100 k at relay pin 30 (vendor splice); resistor limits the fault to ≈ 0.15 mA. −2 pieces, ≈ −$9.
- **J209 box NTC + probe + 180 mm lead:** duplicates TH1301 (board NTC), and the probe's AWG30 lead won't take a Mini-Fit crimp. Move TH1301 away from the ESP32 and delete J209: −1 connector, −1 harness branch.
- Risk: low. If box air ≠ board air matters, keep J209 and delete TH1301 instead.

### 12. Cooling is still open. DECIDE
- As drawn 21.5 K mixed, 47.4 K front-only; fan at 4.8 of 10.8 CFM (cooling.txt). "Why fit a fan and choke it?" has no one-sentence answer.
- **Change:** Ø37 opening + guard (14.4 K) or Ø6.5 holes (16.8 K). Rear grid stays (Chris). Snap the fan to the hole grid at the same time (§5).

## 3. Inventory
Fastener pieces are screws, nuts, studs, posts, standoffs and inserts (washers excluded except deck 2's four). Masses est.

| Group | Qty | Function | Fastener pcs | ≈ g | Verdict |
|---|---|---|---|---|---|
| Front/rear plates | 2 | shell ends, handles | 18 (14 M4 + PE and IMD star + nut) | 1,150 | KEEP |
| Body halves + lid | 3 | shell | 20 (6 M3 + 6 clinch, 4 + 4 panel) | 1,650 | KEEP; bond the lid |
| Feet | 4 | stand | 0 | 2 | REDESIGN |
| LED board, diffuser, pipe, antenna | 4 | display, RF window | 12 (4 standoffs, 4 spacers, 4 screws) | – | KEEP |
| Module end plates | 2 | clamp | 12 (8 thin nylocs, 4 hold-downs) | 1,330 | thicken |
| M6 rods | 4 | clamp | 8 nuts | 230 | KEEP |
| Cell tray | 1 | cells, seam cover | 0 | 380 | KEEP; floor windows ≈ −130 g (option) |
| Top rails | 2 | cells up, sideways | 3 set screws | 210 | KEEP; notch, below |
| Mylar (9 spacers, cap, liner) | 11 | insulation | 0 | 130 | KEEP |
| Series bars A/B/C | 3 | current | 21 (16 M4 + 5 M3 taps) | 290 | KEEP |
| Deck-1 standoffs | 7 | deck 1, rail clamp | 14 (7 standoffs + 7 screws) | 60 | KEEP |
| Deck 1 | 1 | charger, relay | 5 | 290 | SHRINK |
| Bay plate | 1 | copper plane | 15 (5 × 3) | 105 | MERGE |
| Deck 2 | 1 | inverter | 20 (4 posts, 8 screws, 4 washers, 4 inverter screws) | 153 | KEEP; 50 mm posts |
| BMS bridge | 1 | BMS board | 24 | 88 | DELETE |
| SB175 cheeks | 2 | plug load | 4 | 29 | DELETE or make real |
| Bay copper (pos, neg, mod ×3, strap) | 6 | current | 21 | ≈ 400 | REDESIGN in-bar, + rail |
| 40 mm fan | 1 | air | 8 | 30 | KEEP |
| Inline ATM holders | 3 | tap fuses | 0 | 45 | −1 |

**Total ≈ 209 fastener pieces.**
**8 standoff/spacer types:** M4 15 M-F, M4 15 F-F, M4 25 nylon, M4 50 + 1.5 washer, M3 35, M3 1, M3 7, plain 3. Target 5 (delete M3 1, the washer, one of M4 15 M-F/F-F).

**Rail notch (verified):** RAIL_NOTCH x −127…−80 exists only because the − arm runs outboard at y −71…−46. Cell 2 (x −110.7…−74.0) keeps 6 mm of −y flange; cell 7 likewise on +y. The other rail holds the far shoulder, so it isn't free, but "every cell positively held" is thin there. Moving the − riser inboard (y −46…−24, offset made in the upper flange) removes the notch on both rails and gives 100 % bend support. Conflicts: bay standoff (−135, −27), shunt, NEG_CUT. Risk: medium.

**Also noted:** M4 taps in 1.6 mm 5052 tabs are ≈ 2.3 threads (14 plate screws). structure.md checks bearing (32×), not thread strip. Check torque, or use clinch nuts.

## 4. BMS board, ranked
Board coordinates are KiCad mm minus 100 (board-local, y down) where given as "board".
1. **J203 is at the wrong end.** Pack x −72; R911 is at x ≈ 0, J204 at +55. LOAD_P is 125.8 mm of track (111.3 on B.Cu). In2 is a full +BATT plane (8,950 mm²) because the 5.2 A coil current crosses the board; its return crosses the GND plane under the AFE and MCU. Move J203 to x ≈ 18; then In2 can be mostly GND with a +BATT area, so B.Cu tracks reference GND. Re-check B15/B26 for why In2 was kept.
2. **Mounting:** §2 finding 3.
3. **The field west of the ESP32 looks autorouted.** B.Cu, pack x ≈ −30…0: diagonals, many short stubs, GND pour pulled off both outer layers there. F.Cu GND is 22 pieces, B.Cu 20. 367 vias (GND 133, +BATT 14). Signal vias: CHG_RLY_EN 8 in 77 mm; SH_NSS, LED_FLT, INV_STATE, INV_SET 6 each. Track length / pad MST: BQ_DCHG 1.91, INV_STATE 1.74, AC_SENSE_ADC 1.64, DFETOFF 1.59, TS2_WAKE 1.50. 33 of 1,524 segments are off 45°. Likely root: GPIO assignment; re-assign by side and bus the rest. (Cause not proven.)
4. **21 items without a silk designator:** U302, U601, U801, U1001, Q401, Q1101, Q1102, D501, C301, C411, C413, C1204, R411, R604, R705, R804, R905, R906, R1001, R1101, SG1301. Breaks layout.md §5; STATUS calls it a choice. ICs at least should have refs.
5. **VBUS** 85 mm (MST 62), cutting the top pour between J601 and U302. Place U302 nearer USB.
6. **+5V at trunk width** (up to 2 mm, B.Cu, right side) feeding U801/U802, mA buffers. Thin it.
7. **TH1301** at board (103, 14), beside USB and the ESP32: reads ESP32 heat.
- **Good:** cell RC ladder rows, mirrored left/right connector pairs, Q801/Q802 stack, In1 solid, no tracks on In1/In2, buck hot loop tight, J206 keying. Gate file says ORDER with 0 blockers; findings 1–2 above are layout-level, not electrical errors.

## 5. Looks
- **Hero is not the product.** Every hole is lit; only the 309 checkerboard positions have pixels, at ≤ 5 W typical. The "pipe" glows but no LED sits at z 303.4 (last LED row 296.8; no LED listed for it). It is the antenna window. Add LEDs or render it dark.
- **Red slivers, right column:** the last holes end at y 80.2, the diffuser at 80.0. PANEL_Y 82.5 fits inside the 83.15 lips.
- **Lid scatter:** openings at y −52, −47, 0, 42 and x −120, −32, 138, 144. Button to y −47 (SB175 line), inlet and outlet on one x. Outlet and inlet are under the front handle, so plugged cords block it.
- **Rear:** four fan screws off the grid. Fan centre (7.78, 296.78): each screw is 0.44 mm per axis (0.62 mm radial) from a node, inside a Ø4.3 fan hole's 0.65 mm slack ⚠️ fan hole unread; the CAD uses 3.4.
- **Render faults:** floating PE barrel near the pipe (`v17b_04`, `v17b_05`); terminal and tap screws hovering without the pack straps (`v17b_06`).
- **Top view:** standoff groups share no rows; LED and GV14 wires cross over the contactor.
- **Underside:** seam at y +24, off centre.
- **Text:** "WE WILL WIN" in unlit 5-row pixels is hard to read at the hero angle. Chris's choice; flag only.

## 6. Already great, don't touch
Tray + two rails + end plates (one part doing three jobs); front datum with a floating rear as a concept (fix the tabs); rods at 0.207 h; busbars on top; one copper plane; inverted GV14; Z-strap service disconnect; fan flat on the rear plate; F 15 facets and red; captive nylocs; J206 keying; 2-FET precharge; top-down assembly check; live-quoted cassette prices; the losing-options docs and the shock/FE write-up.

## 7. Claims found false or stale
| Where | Claim | Reality |
|---|---|---|
| module-mounting §4, structure §2a | rear floats 3 mm | 0.96 mm (§2.1) |
| module-mounting intro, §4a | −$61 / $132 replaces $193 | omits the new $16.34 liner: ≈ −$45 |
| module-mounting M1 | every cell held | cells 2 and 7 have 6 mm of flange on one side |
| README copper table | nothing above 4.4 A/mm² | 5.2 at 210 A at the rail corner |
| README checks | 1.4 mm under the lid | true for CAD wires; ties not modelled, drawn nibs go through it |
| README | "wire bend radius not checked" | superseded: wire_router checks it |
| README | BMS 140 × 65 (also tower17 docstring line 4) | code 160 × 65 (`BMS`) |
| README steps 10, cooling, footprint | fan spacer frame | dropped (D41a) |
| README step 2 | 4 deck-1 screws | 7 |
| README open items | J3 overhang; shunt 2×5 pigtail | superseded |
| structure §2a | rail yields at 18 g | module-mounting §5: 10 g |
| structure §2 | hold-downs y ±40, T-nuts | HOLD_Y 46, thin nylocs |
| budget.md | BMS $150 | STATUS: NextPCB $787.70 + shipping |
| budget.md | harness ≈ $105 (incl. signal $40) | $495 est. to $2,245 quoted |
| budget.md | SCS table | pre-cassette (flagged in its header) |
| harnesses.md | two length tables | §3 and §3b conflict; §3b is current |
| tower17 `led_header()` | Micro-Fit 1×3 | Mini-Fit Jr 2×2 |
| CLAUDE.md / owner rule "catalog only" | – | lid inlet, outlet, button and antenna still unpicked |
| README step 16 / D44 | PE lug with star washer | the powder-coated lid holding the mains parts is bonded only by its six M3 screws; check the bond |
