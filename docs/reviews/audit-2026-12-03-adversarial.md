# Adversarial audit: v17-audit-fixed (279a92d), 2026-12-03

Reviewer: independent; I did not write this design or take part in tonight's reviews. I ran no CAD build. I read the source, the 24 DXFs, parts.json, full_run.log and the STLs in `cad/out_tower17/stl` (bounding boxes only), and SendCutSend's live pages (fetched 2026-12-03, URLs at the end).

**Verdict:** the DXFs are clean files. Units are mm, every contour closes (worst endpoint gap 3e-14 mm), and there are no duplicate or zero-length entities. Most of the fixes are in the geometry. But:
- the SCS total has not been shown to be under $2,000;
- the BOM can't be bought from as it stands;
- two of the "deflect (reviewed)" proofs in the assembly check describe moves that can't physically be done.

Counts: **0 BLOCKER, 6 MAJOR, 9 MINOR.**

## MAJOR

**A1. The SCS order is not shown to be under $2,000. Headroom is [SCS price] and at least five cost items are left out.**
- `bom_v17.py` prints [SCS price]–[SCS price].
- Its own notes say these are not priced:
  - copper bends (bus_pack_pos, bus_pack_neg, strap_main: 6 bends);
  - 14 M4 taps in the body halves (B: "6 M4 taps NOT added");
  - 8 M3 taps in the two end plates;
  - 5 M3 taps in the copper;
  - 10 clinch nuts (bom.md:89 "not in the SCS price yet");
  - powder coat on plate_rear ("powder coat not added", bom_v17.py:63);
  - shipping to Canada.
- Five more lines are price × geometry-ratio scalings (⚠️): A, lid, bus_mod_*, mylar_cap, diffuser.
- With ~27 taps, 10 hardware inserts, 6 copper bends and one powder-coated plate, the extras alone can plausibly use up the [SCS price].
- **Fix:** put every part into one SCS cart tonight with taps, hardware, bends and finishes selected, and record the cart total as ✓. If it's over, drop plate_rear powder or move the copper to another vendor.

**A2. The "flex tail bent up and back over the rear plate top edge" can't be done.** It is the stated reason for 13 of the 15 deflect exemptions in `assembly_v17.py:137-138` and README step 2 (line 70).
- The rear plate top is at **z 391.3** (plate_rear.stl; the handle rises 52 mm above H) at the tail's y (56–68; the corner radius only starts at y 68.3).
- The tail hinges at its bottom bend (flex_ccs z min 197.2, riser from z ≈ 204).
- Free length above that bend ≈ 114.8 riser + 11 top bend + ≈ 55 top run to J1 (J1 at x −105) ≈ **180 mm**. Fully straightened, it reaches z ≈ 384, 7 mm below the plate edge, and it would still need about 10 mm more to cross the 7 mm gap and fold over the 3.2 mm plate.
- What a builder *can* do is straighten the top bend and tape the tail vertically against the plate's inner face. That is what the step-2 note in the log says ("standing outside the rear edge, taped to the rear plate"). The gap between x −165.8 and −156 is clear of the fan (y ±40) and the relay (x ≥ −156).
- **Fix:** correct the README step 2 / step 11 text and the FLEX_TAIL reason. Better, make the checker prove the move: substitute a straightened-tail solid for flex_ccs (riser extended to z 384 at x −159) in steps 1–10 and sweep against that instead of exempting.

**A3. The relay coil FASTONs (85/86) are pushed on after the tail is plugged into J1, through the tail's top run.**
- The log shows `plug_relay_86/85 passes flex_ccs` in step 12. That is after README step 11 has let the tail down and plugged J1.
- The exemption reason given ("until the BMS step") is false at that point.
- The tail's top run (z ≈ 317–324) lies over the receptacles (x −150…−132, y 62.8–69.2, z 266–286, pull-off 37.6 mm).
- The tail has only 2.6 mm of slack ("short by −2.6"), so once J1 is plugged it can't be lifted out of the way.
- **Fix:** plug relay 85/86 in step 9, straight after deck 2 goes in (J7 is already on the bench), before step 11. Then the existing exemption is true.

**A4. docs/bom.md contradicts itself and the model. Section 3 and section 3a disagree on almost every fastener row, and the plate screws are missing from the buy list.**
- **Front/rear plate screws:** the model has 7 per plate (`SCREW_KJ`, 7 Ø5.5 holes in plate_front, 7 + 4 fan holes in plate_rear) = **14**.
  - bom.md:87 says "6 + 6" and "PEM nuts in the body". The body has M4 taps (Ø3.3 × 8 in A, × 6 in B).
  - **Section 3a has no plate-screw row and no washers** for the Ø5.5 float holes.
  - The F5 fix (Ø5.5 needs a washer) therefore has no washer to buy.
- **Hold-down:** bom.md:77 says "4, captive nylocs"; bom.md:106 says "M4 × 20 + DIN 439, qty **12**". The model has 4 hold-down screws (`hold_slots`) and 8 pockets (4 hold-down + 4 deck-1 standoff).
- **Flex taps:** 5 (bom.md:74, model 5 Ø2.6) vs 6 (bom.md:104).
- **Rod cut length:** "327.5" (P19, bom.md:55) vs "326.3" (3a and `tower17.py:653`).
- **Charger feet:** section 3 lists "4 (2 foot + 2 side)"; 3a lists 4 + 4. The fix note says M3 × 14, but 3a says M3 × 16.
- **Lid panels:** "M3 × 4" (bom.md:89) vs "M3 × 8" (bom.md:117).
- **Rod nuts:** "all-metal lock × 8" vs the model's front nyloc + rear ISO 7042.
- **Fix:** delete section 3, keep 3a as the one buy list, add the plate rows (14 × M4 × 8–10 button + 14 × M4 washer, ISO 7089 OD 9) and correct the quantities above. Then add a script check that compares the buy list's quantities with the model's solid count per `screws_*` part.

**A5. SCS doesn't offer a "CLS" M3 clinch nut, and the drawn Ø4.25 is below the hole for the M3 nut it does stock.**
- SCS's M3 nut is **S-M3-0**: hole H .168" (+.003/−0) = **4.27–4.34 mm**, center to edge/bend area ≥ .250" (6.35 mm). The stainless SP-M3-0 needs .166" and 6.35/7.95 mm.
- The DXFs have Ø4.25 (lid × 4, body A × 3, B × 3) and `fasteners17` accepts 4.22–4.28.
- I estimated the edge distances: lid panel holes are ≈ 7.0 mm from the cut-out edge (sx/2 + 7.5 − (sx/2 + 0.5)), and the body holes are ≈ 10 mm below the lip bend. Both pass the .250" rule.
- SCS installs hardware before powder and caps it, so ordering through SCS works.
- **Fix:** draw Ø4.30 and name S-M3-0 in the BOM and the hardware step.
- **Second issue:** `fasteners17` passes a Ø4.25 hole in body_half_A/B as **M4 clearance** (4.3 − 0.06 tolerance). The audit-sheet flagged this and it is still open. Remove "M4" from the body rows, or narrow the tolerance to ±0.02 mm.

**A6. Z-strap at 15 mm × 3.175 for 215 A: the strap itself is fine, but its M6 foot joint isn't.**
- **Strap conductor:** R = 1.72e-8 × 0.1 / 47.6e-6 = 36 µΩ per 100 mm, so P = 215² × 36e-6 ≈ 1.7 W per 100 mm.
  - With both ends held at the terminal temperature, the mid-strap rise is P·L / (8kA) ≈ **1.1 K**.
  - Self-heating is negligible. The strap is conduction-dominated and only runs a few K above the MRBF and GV14 terminals.
  - The net section at the Ø6.4 foot hole is (15 − 6.4) × 3.175 = 27.3 mm², or 7.9 A/mm² over a few mm: acceptable.
- **The joint:** the foot overlap is ≈ 15 × 15 mm = 225 mm² of bare C110 (SCS offers no plating at .125) under **one M6**. That is **≈ 0.96 A/mm²**, about 3× the usual ≈ 0.3 A/mm² for bare bolted copper (CDA practice ⚠️ from memory, not re-read).
- Tonight's change also cut the foot to −16.8, leaving the M6 hole centre 6.8 mm from the end (1.06 d).
- The joint is the service disconnect, so it is remade repeatedly.
- **Fix:**
  - bench-test the strap joint at 175–215 A with a thermocouple or IR before calling 215 A continuous;
  - specify the M6 joint torque, a Belleville and contact grease in torque.md;
  - if it runs hot, widen only the foot (it must clear the GV14 on lift-out, so a 15 mm column with a wider foot pad toward +x where the in-bar is).
- **Related, not tonight's change:** at 215 A the MRBF 250 runs continuously at 86 %, and the 125 % sizing convention calls for ≥ 269 A. That deserves a line in docs/power-train.md.

## MINOR

- **m1. The queue item "REL_W 0.8 → 1.0" was not done** (`flats17.py:137` is still 0.8).
  - SCS's rule (bend-relief guide) is width ≥ t/2 = 0.80, so it passes with **zero margin**.
  - The same goes for depth. REL_D 3.0 and LIP_REL 3.0 against SCS's t + R + .02" = 1.6 + 0.89 + 0.51 = **3.00 mm**, with no margin for ±0.13 mm cut tolerance.
  - **Fix:** REL_W 1.0, REL_D and LIP_REL 3.3.
- **m2. bendcheck still passes relief violations.**
  - **Width:** the end probe sits 0.5 mm past the bend end, so any relief ≥ 0.5 mm wide passes. A 0.6 mm relief (below SCS's t/2 = 0.8) passes.
  - **Depth:** it uses R = 0.8 (`MAT`), not SCS's .035" = 0.89, and probes to t + R + 0.5 = 2.9 mm. A 2.95 mm-deep relief passes but is below SCS's 3.0.
  - **Fix:** probe at end + 0.5·t, check width ≥ t/2 explicitly, and use R = 0.89.
- **m3. The assembly tool check skips flex_ccs for every driver and socket** (`assembly_v17.py:147`, "laid over after the screws").
  - The flex is placed in step 1 with the module, so the comment is false.
  - It hides real driver hits on the flex (the spine on the cell tops and the ring tabs on the taps).
  - **Fix:** skip only the tail volume, and only while the tail is deflected.
- **m4. DEFLECT entries match all of flex_ccs** (prefix "flex_ccs"), not only the tail.
  - A deck or plug that crushed the spine or a ring tab would be exempted under the tail's excuse.
  - **Fix:** split the flex into `flex_ccs_tail` and `flex_ccs_spine` and exempt only the tail.
- **m5. The end-plate nut pockets are open through both faces in x** (`tslot()`, cut box x ± 5 vs EP_T/2 = 3.97).
  - Nothing holds the DIN 439 nut in x until the screw is in.
  - The rear nuts sit 2.8 mm from the rear plate (swelling gap). A nut that creeps out on the bench can't be pushed back once the module is in, and the screw goes in blind from below (README:154, "pack on its side").
  - **Fix:** a Kapton patch over each outer pocket window on the bench, in README step 1.
- **m6. The rear hold-down still clamps the rear end plate, which is meant to float 2.85 mm for swelling** (structure.md:28). This queue item is still open, and torque.md has no hold-down row.
  - **Fix:** rear 2 hold-down screws snug only (≤ 0.5 N·m) with threadlocker, written in torque.md. Or use a shoulder screw.
- **m7. The Ø3.3 M4 tap holes don't match SCS's chart** (M4x0.7 = 3.41 mm for sheet).
  - SCS says it resizes automatically, so this isn't a reject.
  - `fasteners17` TAP M4 (3.3, 3.3) should read 3.41 so the table follows the vendor.
- **m8. A 0.16 mm jog in the body outline at each top tab.** The lip notch floor (s_lb − 3.0 = 423.98) sits 0.16 mm above the top-tab relief floor (423.82) at x = xr + 3 and xf − 3.
  - This is harmless, but it's a sub-kerf step that SCS's DFM may flag.
  - **Fix:** set LIP_REL so the notch floor equals s1, or lower it by ≥ 1 mm.
- **m9. Stale docs.**
  - structure.md:15 "cells stand in the bent cell tray (D47)": the v17 model has no tray part, and `flats17` still has `tray_flat`/`rail_flat` writers that nothing calls.
  - README:154 "pack on its side" isn't one of the numbered steps.
  - DFM_report label drift (copper m3, not re-checked).

## Fixes verified OK (against the DXFs and source)
- **Lip (F1):**
  - The lip bend runs xr + 12 … xf − 12 (−153.75 … 163.49) and the notch is 3.0 below the lip bend.
  - No outline corner lies inside a bend span within 6 mm.
  - The lip flat is 7.03 (≥ 6.48) and formed 7.7 (= SCS .303", 0 margin, as audit-sheet M1 already noted).
  - The lid still locates: it is held by the 6 skirt screws, with the lid 0.5 mm short of each plate.
- **Lid gap (F2):** WL = W + 2(T + 0.8): lid 178.8 vs body 174.0 ✓.
- **Float holes (F5):** plate Ø5.5 (7 front, 7 + 4 rear) ✓, lid skirt Ø4.5 × 6 ✓. Webs: front 2.60, rear 1.68 ✓.
  - The washers are not bought (see A4).
- **Copper M3 taps:** Ø2.6 on bus_A/B/C, pack_pos and pack_neg (5) = SCS sheet chart 2.60 ✓. SCS taps C110 .125 up to M10 ✓.
- **Slotted series-bar holes:** bus_A/B/C have one Ø6.6 plus three 3 mm × 6.6 obrounds along x (stack direction) ✓.
- **pack+ relief:** 4.5 deep below the strip edge, i.e. 6.35 below the bend line, vs SCS 4.95 ✓; 3.2 wide ≥ t/2 ✓.
- **Strap foot flat = model:** the DXF foot ends at y −16.8; the M6 hole edge is 10.1 from the bend ✓ (but see A6).
- **DIN 439 pockets:** NUT_H 2.2 in a 3.1 pocket; nut AF 7.0 in a 7.3 slot (can't rotate: across corners 8.08) ✓.
- **Rod tails:** the model has 7.0 rear / 7.5 front, L = STACK_L + 14.5 ✓ (the BOM P19 number is stale, A4).
- **DXF files:** INSUNITS mm, closed contours, 0 duplicates, 0 zero-length, CUT and BEND layers only.
- **Minimum part sizes against SCS:**
  - chg_bracket 14 × 39: bend minimum .375 × 1.5" ✓; it isn't powder coated, so the 1 × 3" coat minimum doesn't apply.
  - pipe_f 8.8 × 154.6: acrylic minimum .187 × .375 ✓.
  - Mylar is offered (.010, min .5 × .5") ✓.
  - G10 minimum 1 × 2" ✓.
  - Tapped parts ≥ 1 × 1.5" ✓.
- **Copper bends:** offered at .125, R .050" = bendcheck CU R 1.27 ✓, min flange .471" (strap 18.2 / 33.9) ✓.

## Not verified
- Nothing was uploaded to SCS's live tool. That is still the decider for A1, A5, the copper bends and G10 waterjet hole minimums (deck1 Ø3.4 in .250 G10).
- I didn't run any CAD sweeps, so A2 and A3 rest on STL bounding boxes, not on a sweep.
- The extra free length of the flex tail is estimated (≈ 55 mm top run).
- Joint current-density guidance (A6) is from memory ⚠️.
- I didn't re-check the per-material tap hole-to-edge distances (they weren't on the copper page).
- I didn't check charger M3 × 14 vs × 16 against the deck 1 + bracket + nyloc stack (6.35 + 1.6 + 4 = 11.95, + 1.5 pitch = 12.7, so × 14 fits).
- I didn't verify whether SCS fits hardware into parts with 30°/60° bends (their only stated exclusion is acute bends).

Sources: sendcutsend.com/blog/guide-to-designing-bend-reliefs/, /services/tapping/, /materials/processing-min-max/, /services/hardware/, /guidelines/hardware/catalog/, /materials/min-max/, /services/powder-coating/, /materials/copper/ (all read 2026-12-03).
