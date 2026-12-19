# Review pass 11: independent review of D53–D57 and the v17 SendCutSend flats

Reviewer: fresh-context teammate. I did not do this work. Date: 2026-12-03. Model: tag `v17-step-clean`, DXFs `versions/v17-option-d/scs_dxf/*.dxf` (written 12-03 05:11), run log `~/renders/full_run.log` (05:11).
Method: read the decisions, flats17.py, bay17.py, the clearance and bend checks, bom.md, torque.md, harnesses.md and issues MB-5/6/15–18. Parsed every DXF with ezdxf and measured the bent parts. Read SendCutSend's rules (bending guide, bend-relief guide, bending calculator, processing min-max, copper/G10/Mylar pages; fetched 2026-12-03). No full CAD build was run. Nothing in the repo was edited.

**SCS numbers used** (sendcutsend.com, fetched 2026-12-03):
- Relief depth ≥ t + R + 0.02″, measured from the bend line: copper .125 **.195″ = 4.95 mm**, 5052 .063 **.118″ = 3.0 mm** (bending calculator table).
- Relief width ≥ t/2.
- Min corner-relief distance from a bend line: .030″ (0.76 mm) for 5052 .063, .038″ for copper .125.
- Features ≥ ½ die width from the bend line: copper .125, die .630″ → **8.0 mm**; 5052 .063, die .472″ → **6.0 mm**.
- Min flat part for bending: .375 × 1.5″.
- G10: waterjet only. No tapping or countersinking. Internal radius ≥ .032″.
- Copper: tapping M2–M10 offered; no countersinking.
- Mylar Clear: .005/.010″ offered.
- Not read: SCS's per-material min hole and min web for copper and G10 (the specs panel didn't render) ⚠️.

---

## BLOCKER
None found that makes a part impossible. The five MAJORs below would each produce a wrong or rejected part if ordered today.

## MAJOR

**M1. bus_pack_pos and bus_pack_neg: the bend reliefs are about 3 mm too shallow (SCS needs 4.95 mm from the bend line; drawn 1.85 mm).**
- **pack+** (`bay17.py:43–49`, `flats17.py:215`):
  - Bend 1 line at y −23.15; relief root at y −25.0. Root to bend line = **1.85 mm**.
  - SCS copper .125 relief depth is .195″ = 4.95 mm from the bend line, so the root must be at y ≤ −28.1.
  - The comment "depth past the bend zone" (bay17.py:45) is false: the root sits exactly on the bend-zone tangent (BA 3.69, zone −25.0…−21.31).
- **pack−**: same pattern.
  - Bend 1 at x −116.85; the 2.5 mm gap that separates the Z from the strip ends at x −115.0. Root to bend line = **1.85 mm**.
  - Gap width 2.5 ≥ t/2 = 1.6 ✓.
  - This is the same class of error Chris caught on pack+ (a partial-width bend beside flat material), still present on the − bar.
- **Fix:**
  - pack+: run both reliefs to y −28.2. Webs to the cell-7 hole (2.7 mm) and the tap (2.8 mm) stay ≥ 2 mm.
  - pack−: start the gap at x −111.8.
  - Re-run the web check.

**M2. bus_pack_pos: the cell-7 stud hole and the T5 sense-tap hole sit inside the bend's deformation zone. The DFM check only looks at the 5191 hole.**
- Measured from the DXF, bend-1 line at y −23.15. The rule is 8.0 mm (½ die .630″; the repo's own rule, `v16-decisions.md` SCS table).
- **Cell-7 M6 stud hole** Ø6.6 at (129.34, −33.5): edge **7.05 mm** from the bend line. ✗
  - It lies inside the step's x span (108–132), right over the die V.
  - It's a clearance hole that must drop over a welded stud, with a second stud 37 mm away and 0.3 mm radial play. Ovalisation can stop it seating.
- **T5 tap** Ø2.5 (M3 tapped) at (110.86, −31): edge **6.6 mm** from the bend line. ✗ A distorted tapped hole carries the cell-7 sense current.
- `flats17.py:243` reports only "pack+ 5191 hole: 12.0 OK". The strip-side holes are never measured.
- **Fix, without moving the 5191:**
  - Move the step to rise from the strip edge: PP_YE −25 → −21.
    - Bend line at −19.15: cell hole 11.05 mm, tap 10.6 mm. ✓
    - 5191 hole to bend: 12.0 → 8.0 mm, exactly at the rule.
    - Flange 23.3 mm. ✓
  - Corner reliefs then go into the strip to y ≤ −24.1.
  - Re-check: bay-plate notch, deck-1 POS_CUT, riser to bus_B (12.0 mm today).
  - Make flats17 measure every hole and slot against every bend line it overlaps in x.

**M3. body_half_A/B: the −y module-locating foot slots are 3.10 mm (A) and 2.65 mm (B) from the floor-to-facet bend. Rule 6.0. Not checked.**
- DXF: slots x ±147.8…156/159, y 76.6–86.9 against bend y 90.0 (A); y 28.15–39.35 against bend 42.0 (B).
- `flats17.check()` receives only `holes` for the body halves. `key_slots()` and `hold_slots()` are never passed, so "closest hole edge 7.9 mm OK" is true but blind.
- The A-side (−y) slots are the module's lateral datum (`key_slots`: "−y feet locate the module sideways"), so a bulged slot is a loose module.
- **Fix:**
  - Pass slots to `check()` for the body halves.
  - Either move the key slots ≥ 6 mm from the bend line (shorten the feet ~3.5 mm, or move the bend), or make the foot locate in the G10 floor only and open the shell slot to a generous clearance.

**M4. body_half_A/B: the end-tab reliefs are 1.5 mm deep against SCS's 3.0 mm. The top tab runs into the 30° lip bend.**
- **14 tab bends** (8 on A, 6 on B): relief 0.8 mm wide (= t/2, OK) but only **1.5 mm** past the tab bend line (`flats17.py:155`, `REL_W`, `xb - sign*1.5`). SCS 5052 .063 relief depth is .118″ = 3.0 mm.
- **Top tab** (screw row z 312.35, D44): its upper edge is 0.32 mm from the lip bend line at s 427.14 (A) / 379.14 (B).
  - That is inside the 30° bend zone (±0.41 mm). SCS minimum corner-relief distance is 0.76 mm.
  - Its 0.8 mm relief slot straddles the lip bend line, so the lip bend's end runs into the cut.
  - In 3D the lip leans inward over the tab with ~0.5 mm clearance (my calculation; no check sees self-intersections within one part).
- body_half_B was quoted live without a warning. SCS's uploader evidently doesn't flag this, so a clean quote is not proof that the part will form.
- **Fix:** relief depth 3.0 mm, and either drop the top tab to TAB_H 8 or move its centre ≥ 1.5 mm down (the PE lug moves with it), or cut a corner relief.

**M5. The new `bendcheck17.py` would not have caught M1–M4. It only probes 0.5 mm past each end of each bend line.**
- It passes any relief, however shallow.
- It ignores holes and slots near bends (M2, M3).
- It ignores bend-to-bend corners (M4) and the SCS min flange / part size.
- MB-17 told Chris: "every bend line … must run edge to edge or end in a relief, or the run fails". That is true, but it isn't the manufacturability check his rule asks for ("Checks cover manufacturability: bends and reliefs, minimum features, fab rules").
- **Fix:** extend it:
  - relief root ≥ t + R + 0.5 mm from the bend line (table per material);
  - every cut loop vs every bend line in its x/y span ≥ ½ die;
  - tab ends ≥ 0.76/0.97 mm from any crossing bend;
  - flat ≥ .375 × 1.5″.
  - Prove it fails on today's pack± and body halves.

**M6. Docan studs to deck 1: 1.25 mm nominal, with an unconfirmed reference and no tolerance stack (D56; MB-5 told Chris "studs end 1.25 mm under deck 1").**
- Model: terminal face z 194.02, stud top 214.02 (`DOCAN_STUD 20`, "measured from the terminal face ⚠️ assumed"); deck-1 underside 221.63 − 6.35 = 215.28.
- Unaccounted:
  - G10 .250 thickness tolerance (NEMA LI-1 ≈ ±0.6 mm ⚠️ from memory);
  - the 25.5 mm "25 + washer" standoff;
  - cell height tolerance;
  - stud weld height;
  - deck sag 0.5 mm at 5 g (FE estimate).
- Any one of these consumes the gap. The result is 16 live stud tips bearing on deck 1 and fretting it under vibration.
- **Better fix, and it simplifies:** cut Ø10 clearance holes in deck 1 over the 16 studs. G10 holes cost nothing, and deck 1 already has cuts there.
  - Then the 5.5 mm module drop, the non-stock 25.5 mm standoffs and the 5.5 mm of height can be reverted (422.6 → 417.1 mm).
  - Check webs to POS_CUT (cell-7 stud is 7 mm outside it) and to the standoff holes.

**M7. W3 (B+ fused within 178 mm) passes by 1 mm on an ordered harness length (D55; MB-18 cart line C02 "B+ 142 max").**
- 142 ordered + 35 board = 177 ≤ 178.
- Cable vendors hold length to roughly ±5 mm or more on a 142 mm lead (⚠️ NextPCB's tolerance not read; IPC/WHMA-A-620 tables not read). A +2 mm part breaks the rule.
- The board copper is "counted along a path ≥ 1.4 mm wide", which is a generous way to measure.
- The rule's source is "ABYC E-11 ⚠️ from memory".
- **Fix:**
  - Order B+ at 130 mm with "−0/+5" on the drawing (route 113 + ring; check the M8 ring barrel). Or move F201 closer to J3.
  - Read ABYC E-11 or drop the claim of compliance.

**M8. Blue Sea stud threads are stated three ways, and the fastener list buys metric nuts for them.**
- The 5191 stud is "M8" (`torque.md`, `harnesses.md` H2, bay17 `nut_strap_top` M8) and "3/8 in (M10) stud" (`fuse-optifuse.md`). harnesses P1b/P3 use 3/8″ rings on the 2151 studs, while H2 and the MB-18 cart (C02, C11–C13) use "M8 ring".
- Blue Sea is a US marine maker; its studs are almost certainly UNC (5/16-18 / 3/8-16), not M8/M10 ⚠️. bluesea.com refused my fetch (403), and torque.md says its own Blue Sea values are "search summaries, pages not opened".
- `bom.md` §3 orders "M8 × 5 nuts (… strap top, 2151 studs × 2)". These won't thread onto 5/16-18 studs.
- The vendor-built harness rings in the NextPCB cart are being specified now.
- **Fix:**
  - Open the Blue Sea 5191/2151 spec sheets in Chrome and record thread and stud for each terminal.
  - Use the supplied nuts.
  - Size rings to the stud: an M8 ring (Ø8.4) on 5/16″ is OK; on 3/8″ it does not fit.

## MINOR

**m1. D57 text, MB-17 and the DFM report carry stale or mislabelled numbers.**
- D57 (v16-decisions.md) and MB-17's "Built and clean" post say "step x 113–129, 16 mm, 3.4 A/mm²". The bar is now 108–132, 24 mm, 2.3 A/mm² at 173 A (MB-17's later post is right; the decision row isn't).
- DFM_report: "riser flange pos 27, neg 32 mm" is a hard-coded `130 - 103` / `147.5 - 115`, not measured.
- "copper pack Z joggle height 59.0" is Z_P1 − Z_BB. The real pack-bar offset is Z_P0 − Z_COP = 52.6 mm (riser 50.06).
- "5191 hole edge 12.0 from the bend centre" is measured from the bend-2 tangent. It is 13.9 from the bend line, so the label is wrong but conservative.

**m2. torque.md is stale after D54/D56.**
- It still lists "Cell pole screw M4 × 8, 1.5 N·m". The cells now have welded M6 studs with M6 nuts, and there's no value for those (read Docan/EVE).
- Fan: "M3 × 22 into the tapped plate", while D54, tower17 `fan_screws()` and bom P5 say thread-forming M5 × 10 from outside through Ø5.5. So torque.md (M3 × 22), bom P5 (M5 × 10) and D49 ("taps Ø2.5, M3 × 22") disagree.
- Tap screw: M3 × 6 (torque.md) vs M3 × 5 (bom §3, tower17:744).

**m3. The assembly check still drives the 16 cell joints with a Ø6 screwdriver.**
- `SOCKETS["screws_term"] = (1, 3.0, 1.8)`; the log says "driver on screws_term (16 screws): clear".
- Since D56 these are M6 nuts on studs that protrude 11.6 mm above the nut. They need a 10 mm **deep** socket, OD ≈ 15 mm.
- The cell-7 nut is about 9.8 mm (centre) from the inside of the new pack+ riser, leaving ≈ 2.3 mm for a Ø15 socket (my calculation, not swept).
- **Fix:** model the real socket and re-sweep.

**m4. Clearance check blind spot: the Docan studs and nuts (`screws_term`) are in neither POS nor NEG (`clearance_v17.py:18–23`).**
- So the pack+ and pack− terminal studs of cells 7 and 0 are never measured against chassis.
- My hand estimate is ≥ 15 mm to the end plates and ≈ 20 mm to so_deck1, so no violation, but the check can't see it.
- **Fix:** add the cell-0 and cell-7 studs and nuts to NEG/POS.

**m5. bom.md errors.**
- The body halves' 6 M3 clinch nuts (lid screws; DXF Ø4.25 holes) aren't priced on either body line.
- §3 says the plate screws go into "PEM nuts in the body", but the DXF and BOM have M4 taps (Ø3.3) in 1.6 mm 5052. That's 2.3 threads, through powder coat: say which one it is, and check SCS's tapping table for M4 in .063.
- `mylar_cap` says "folded by hand", but D53 made it one flat sheet.
- deck1's "live quote" was of the old .125 outline at .250, not today's DXF (POS_CUT widened in D57).
- Tapping on the copper bars (5 M3 taps) isn't stated in the copper lines.
- "Out of pocket ≈ 1,200" leaves out the inverter's DHL (40.34) and Docan's 5 % card fee (22).
- The SCS sum [SCS price] and the bought sum 1,187.78 check out ✓.

**m6. Web rules are self-chosen.**
- flats17 `WEB = {g10x 1.9, g10 1.6, cu 2.0, al 1.55, acr 1.5}` aren't SCS figures; the per-material panel wasn't read.
- deck2 1.70, g10_bay 1.75 and plate_rear 1.68 sit within 0.1–0.15 mm of these invented limits.
- plate_rear's fan-grid web (1.68 vs "half of .125") is flagged ⚠️ in tower17:167, but bom.md marks the plate ✓ on the strength of a quote.
- **Fix:** read SCS's G10/6061 spec panels in Chrome.

**m7. Through hex "pockets" in the 3.175 mm G10 bay plate engage only part of the head.**
- Engagement is 3.175 of 4.0 (M6), 5.3 (M8) and 6.4 (M10) mm head height.
- The M10 head protrudes 3.2 mm below the plate toward deck 1.
- SCS can't cut blind pockets (waterjet), so "pocket" means a through hex.
- Anti-rotation is adequate if the epoxy bead is there. Confirm the protrusion against the standoff/deck-1 space; the run passes, so it's probably fine.

## NOTE

- **n1.** pack+ step current: 24 × 3.175 = 76.2 mm², 3.3 A/mm² at the 250 A fuse rating, fine. The strip under the step necks to 21 mm (y −46…−25) at x 104.8–108 and carries about half the current, fine.
- **n2.** chg_bracket flat 14.0 × 38.97 mm against SCS min .375 × 1.5″ (9.5 × 38.1): passes by 0.87 mm on one axis. If the bend deduction moves, it fails. Holes 8.04/10.53 mm from the bend line ≥ 6.0 ✓ (the "unread" ⚠️ in DFM is now answered: ½ die = 6.0 mm).
- **n3.** strap_main: both bends full width, foot hole 10.1 and top hole 22.8 mm from the bend lines, flanges 19.4/33.9 ≥ 12.0 ✓. The wider top pad starts 18.7 mm past the bend ✓.
- **n4.** Lid: slots 6.55/7.35 mm and holes ≥ 9.2 mm from the bends ✓; U-channel 2:1 ✓.
- **n5.** Fan: CN100 is 12 V 0.4 A max against the fan's 0.26 A ✓. The fan page wasn't opened (sameskydevices 403 for me too). "≈ 18 CFM" is a network model; the 400 W inverter claim stays unproven until the bench test, which is correctly flagged.
- **n6.** Copper countersinks aren't offered at SCS; none are used ✓. G10 tapping isn't offered; none is assumed ✓ (T-nuts and through standoffs). Mylar .010 is offered ✓.
- **n7.** BOM fastener takeoff: "SB175 studs ¼-20, torque unknown" is listed as a stop-assembly unknown. It's still open.

## What I could not verify
- SCS per-material min hole and web for copper and G10.
- Blue Sea stud threads (site 403).
- Docan's stud reference and tolerance.
- NextPCB cable length tolerance.
- ABYC E-11 text.
- The fan datasheet.
- Whether SCS's live uploader rejects M1/M3/M4: re-upload pack± and the body halves and read its warnings, as mech-process item 5 says.

## Addendum (team-lead question: body-half tab reliefs, and bendcheck17)
- **Measured** (body_half_A.dxf, front tab at s 18.75–28.75):
  - The relief slots run x 171.5→175.49, i.e. 3.99 mm long, perpendicular to the tab bend line (x 173.0).
  - They are 0.80 mm wide along the bend line (s 17.95–18.75 and 28.75–29.55).
  - So the "4.1 mm wide, 0.9 mm deep" reading swaps the two dimensions. In SCS's terms:
    - **width** (parallel to the bend line) = 0.80 mm;
    - **depth** (past the bend line into the panel) = 173.0 − 171.5 = **1.50 mm**.
- **SCS rule** (bend-relief guide + bending calculator, read 2026-12-03):
  - Width ≥ t/2, **not** ≥ t: 0.80 vs 0.80 → passes exactly, no margin (0.01 mm short if t = 1.6002).
  - Depth ≥ t + R + 0.02″ = .118″ = **3.0 mm** from the bend line: 1.5 mm → **FAIL** (M4). All 14 tabs, both halves.
- **Fix:**
  - REL_W 0.8 → 1.0 mm (margin over t/2, still a narrow kerf-cut slot).
  - Relief root `xb − sign*1.5` → `xb − sign*3.2`.
  - Check that the 3.2 mm-deep root stays ≥ 6 mm from the tab's tapped hole and clear of the body flat's other features.
- **bendcheck17.py verdict:** sound for what it tests, but incomplete (M5). It can't tell a 0.1 mm relief from a correct one, and it would pass every finding M1–M4.
  - It also snaps to 0.01 mm and probes only 0.5 mm, so a relief that merely touches the bend end passes.
  - Keep it as the first gate and add:
    - (a) relief depth ≥ t+R+0.5 mm and width ≥ t/2 per material;
    - (b) every hole or slot within ½ die of any bend line it overlaps;
    - (c) tab/flange edges ≥ SCS corner distance from any crossing bend;
    - (d) min flat .375 × 1.5″ and min flange.
  - Then prove it FAILS on today's bus_pack_pos, bus_pack_neg and body halves before trusting it.
