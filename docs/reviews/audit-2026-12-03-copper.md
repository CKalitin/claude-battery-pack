# Copper audit: every SendCutSend copper part (v17, tag v17-audit-base, 41f2d10)

Reviewer: independent (did not write this design). 2026-12-03.
Scope: bus_A, bus_B, bus_C, bus_mod_pos, bus_mod_neg, bus_mod_in, bus_pack_pos, bus_pack_neg, strap_main (9 parts, all C110 .125″).
Method:
- Parsed every copper DXF in `versions/v17-option-d/scs_dxf/` with ezdxf/shapely (outlines, holes, bend lines).
- Re-derived the flat patterns from `cad/flats17.py` and `cad/bay17.py` and compared them with the 3D Z levels (imported `tower17`/`bay17` constants only; no build).
- Read `clearance_v17.py`, `assembly_v17.py`, `bendcheck17.py`, `full_run.log`, `clearance.txt`, `assembly-check.txt`, `docs/bom.md`, `v16-decisions.md` (D28, D53–D57), `v16-calcs.txt`, `neg_strap_growth.txt` and `pass11-mechanics.md`.
- No CAD build was run and no repo file was edited. Nothing was uploaded to SendCutSend's live quoter (see "Not verified").

## 1. SendCutSend's live copper rules (read 2026-12-03)

Sources:
- sendcutsend.com/materials/copper/ → "C110 COPPER .125″" spec panel (rendered with headless Chromium);
- sendcutsend.com/guidelines/bending/;
- sendcutsend.com/guidelines/tapping/.

| Rule | Value (.125″ C110) | Source |
|---|---|---|
| Stocked | C110 copper .032, .040, .063, **.125**, .187, .250″; H00–H01 quarter hard; thickness ±0.008″ (±0.20 mm) | materials/copper |
| Cut | fiber laser ±0.005″; flatness ±0.030″/ft before cutting; min part .25 × .375″ | materials/copper |
| Min hole / bridge / hole-to-edge | .040″ / .037″ / .038″ (1.0 / 0.94 / 0.97 mm) | materials/copper |
| Bending | offered for .125 copper. Min bend part .375 × 1.5″; max flat 96 × 30″ | materials/copper |
| Inside radius / K / BD90 | **0.050″ / 0.34 / 0.205″** (repo uses R 1.27 mm, K 0.34 → BA 3.691, BD 5.199 mm ✓) | materials/copper |
| Die width | 0.630″ → features ≥ ½ die = **8.0 mm** from the bend centre line | materials/copper; bending guideline ("keep cut features at least ½ the die width away from the centerline of each bend") |
| Min flange | 0.368″ flat (9.35 mm) / 0.471″ formed (11.96 mm) | materials/copper |
| Relief depth | **0.195″ (4.95 mm)** | materials/copper |
| Joggle (bend line to bend line) | 0.506–3.750″ (12.85–95.25 mm) | materials/copper |
| Bend tolerance | angle ±1° (≤ 24″); bend-to-edge ±0.015″, plus ≥ 0.015″ per additional bend | bending guideline |
| Partial bends | "A bend must extend all the way across the area being bent. We can't form partial bends." | bending guideline |
| Contact | flanges ≥ min flange over ≥ 50–60 % of the bend length on both sides | bending guideline |
| Window / recessed bend | die .630″: min window width 0.450″, min bend line to far cutout edge 0.75″, flange-to-frame gap ≥ min hole size. "Recessed bends will have the same minimum width and minimum gap requirements as window bends." | bending guideline, incl. its window-bend figure |
| Tapping | M2–M10 offered on .125 copper; min flat part for tapping 0.949 × 1.5″; tap centre ≥ tap hole/2 + 0.038″ from any cut. **Sheet metal: model the M3 hole at Ø2.60 mm (0.102″)**; tapped holes ≥ ½ die from a bend | materials/copper; guidelines/tapping |
| Finish | .125″: deburring (min part **1 × 3″**), tumbling (0.5 × 1.5″ to 4 × 7″), tapping. **Plating is listed only for .187 and .250** | materials/copper |
| Countersinks | not used on any copper part ✓ | — |

## 2. Per-part table

Notation: t = 3.175 mm. "bend line" = SCS bend centre line as drawn on the DXF BEND layer.

| Part | Flat size (mm) | Bends | Checks | Result |
|---|---|---|---|---|
| **bus_A / bus_B / bus_C** | 135.9 × 25.0 | 0 | 4 × Ø6.6 on Docan M6 studs at 36.95 pitch ✓; M3 tap hole **Ø2.50** (SCS models M3 at Ø2.60) ⚠️; tap centre 5.0 mm from the edge (need ≥ 2.27) ✓; least web 3.75 ✓; tapping min part 0.949″: 25.0 mm = 0.984″ ✓ (just); deburr min 1 × 3″: **0.984″ wide is under the minimum** → tumble instead; J 3.0 A/mm² at 215 A, 7.0 at 500 A (net 22.5 mm at the tap) ✓ | PASS, except tap size (M2) and hole float (M3) |
| **bus_pack_pos** (D57 rotated step) | 60.6 × 105.7 | 2 (Z, opposite) | Bend 1 y −19.15 spans the full step x 108–132, ends in two 3.2 × 3.2 relief slots ✓. Relief root y −24.2 is **5.05 mm** past bend 1 (need 4.95; **0.10 mm margin**) ⚠️. Relief width 3.2 ≥ t ✓. Strip edges beside the step stop at y −21, 1.85 mm short of the bend line, so nothing crosses it: a normal relieved edge flange ✓. Bend 2 y 34.6 runs edge to edge ✓. Joggle bend-to-bend 53.75 (12.85–95.25) ✓. Flanges after the bend: strip side 26.85, top 25.13 flat (27.7 formed) ≥ 9.35 / 11.96 ✓. Contact ✓ (both sides full length). Holes vs bend lines: cell-7 Ø6.6 11.05 mm, T5 tap 10.6 mm (pass-11 M2 fixed ✓), 5191 Ø10.5 9.88 mm from bend 2 ✓ (≥ 8). 5191 hole 4.75 mm from the flange end ✓. M10 DIN 6921 flange (Ø21.8) 2.4 mm from the bend-2 inside tangent ✓. Step 24 × 3.175: J 2.8 / 6.6 A/mm² ✓. Pack copper to chassis 7.6 mm (so_deck1) ✓ | PASS with ⚠️ relief margin; see M1, M4 |
| **bus_pack_neg** (arm corner cut, new tonight) | 119.3 × 50.0 | 2 (Z) | Bend 1 x −116.85 spans the Z flange y −71…−48.5 (22.5 mm). On the +y side a 2.5 mm slot separates it from the cell strip ("tongue", y −46…−21), which runs 23.65 mm past the bend line. This is SCS's **recessed bend**: width 22.5 + gaps ≥ 11.4 ✓, gap 2.5 ≥ 1.0 ✓, far cutout edge ≥ 19 mm (next bend 53.75) ✓. Slot (relief) root x −110.4 is **6.45 mm** past bend 1 ✓ (pass-11 M1 fixed). Bend 2 x −170.6 runs edge to edge (the strip ends at −140.5) ✓. Joggle 53.75 ✓. End flange 28.6 ✓. Node-A Ø8.6: 10.8 mm from bend 2, 9.2 from the end ✓. T1 tap Ø2.5 ⚠️ size. Neck strip → arm 22.4 mm / Z 22.5 mm: J 3.0 / 7.0 A/mm² ✓ (the D28 14 mm neck is gone ✓). DXF matches the 3D model (the model's 0.1 mm sliver into the strip at y −45.9 is not in the DXF: harmless) | PASS (published rules); confirm the recessed bend on the live uploader (N1) |
| **strap_main** (Z-strap) | 37.5 × 82.3 | 2 (Z) | Both bends edge to edge on the 15 mm run ✓. Flanges: foot 21.3, middle 25.3 (joggle ✓), top 35.7 ✓. Foot hole Ø6.4 13.3 mm from bend 1; top Ø8.6 22.8 from bend 2 ✓. Joggle height (ZF − Z_P1) 27.3 mm ✓. **Flat foot ends at y −18.0, the 3D model at −16.8 (1.2 mm longer in reality)**: 1.6 mm (not 2.8) to the GV14 housing ⚠️ (m2). **15 × 3.175 = 47.6 mm²: 4.5 A/mm² at 215 A, 10.5 at 500 A, the worst neck in the + path** (M5) | PASS for SCS; M3 (tolerance stack), M5 (ampacity) |
| **bus_mod_in** | 26 × 52 | 0 | T1 Ø8.6 (GV14 M8), foot Ø6.6 ✓; least web 3.74 ✓; column 18.7 mm: 3.6 / 8.4 A/mm² (M5); deburr min 3″ long: 52 mm is under it → tumble | PASS |
| **bus_mod_pos** | 151 × 37.5 | 0 | T2 Ø8.6, 2151 Ø10.5 (3/8″ / M10) ✓, SB175 D-hole 9.53 / 8.20 (Anderson 180BBS) ⚠️ flat side unconfirmed; webs ≥ 3.13 ✓; run 20 mm: 3.4 / 7.9 A/mm²; at the 2151 hole 17.5 mm net: 3.1 A/mm² at the SB175's 175 A | PASS |
| **bus_mod_neg** | 53.6 × 34 | 0 | Node B Ø8.6, SB− D-hole ✓; D-hole to edge 2.23 mm (≥ 0.94) ✓; run 19 mm: 2.9 A/mm² at 175 A (SB175-limited) ✓; deburr min → tumble | PASS |

### Flat vs 3D Z levels (bent parts)

| Part | From the flat | 3D model | Match |
|---|---|---|---|
| bus_pack_pos | bend-to-bend 53.75 = BA 3.691 + straight 50.064 | strip top Z_COP 197.196 → flange underside Z_P0 249.800: 52.604 = 2R + 50.064 | ✓ flange lands on Z_P0; the 5191 seats at Z_P1 252.975, coplanar with the bay copper |
| bus_pack_pos 5191 hole | 49.73 in the flat | 13.28 past the flange start (y −2 vs −15.285) | ✓ |
| bus_pack_neg | same riser; flange end −199.23; node A 13.5 mm from the end | node A (−134, −59), flange end −147.5 | ✓ |
| strap_main | joggle OML 30.475 (27.3 + t); leg flat 21.585 | ZF 280.275 → Z_P1 252.975 | ✓; foot 1.2 mm longer than the model (m2) |

Live SCS R, K and BD match the repo constants, so the nominal geometry is right. The tolerances are not modelled anywhere (M3).

### Current density (t = 3.175 mm; 215 A = SB175 175 A + inverter 40 A, `v16-calcs.txt`; 500 A burst as asked, though the main MRBF is 250 A)

| Neck | Width (mm) | A (mm²) | J at 215 A | J at 500 A |
|---|---|---|---|---|
| strap_main run / leg | 15.0 | 47.6 | **4.5** | **10.5** |
| bus_mod_in column | 18.7 | 59.4 | 3.6 | 8.4 |
| bus_mod_pos run | 20.0 | 63.5 | 3.4 | 7.9 |
| bus_A/B/C at the tap (midpoint, full current) | 22.5 | 71.4 | 3.0 | 7.0 |
| bus_pack_neg strip → arm / Z | 22.4 / 22.5 | 71.1 | 3.0 | 7.0 |
| bus_pack_pos step | 24.0 | 76.2 | 2.8 | 6.6 |
| bus_mod_neg run (SB175 only, 175 A) | 19.0 | 60.3 | 2.9 | — |

Adiabatic check at 500 A for 30 s in the strap: ΔT ≈ J²ρt/(c·d) = (10.5 A/mm²)² × 1.72e-8 Ω·m × 30 s / (385 × 8960) ≈ **17 K**: the burst is fine. The continuous case is not (M5).

### Clearances (from `clearance.txt`, plus hand checks of what the script leaves out)
- + to −: 10.9 mm at the SB175 nuts ✓; pack copper to chassis 7.3 mm (relay tab), 7.6 (bus_pack_pos ↔ so_deck1) ✓; to the series bars 12.0 ✓.
- **Not in any set:**
  - `screws_term` (all 16 Docan M6 studs and nuts), so the pack± studs are never checked;
  - `screws_tap` (the M3 heads on the pack± bars);
  - `ledboard_*` (node-A potential) is not in NEG for the + to − rule.

  Hand-checked:
  - cell-7 + stud/nut to the front end plate ≥ 13 mm, to so_deck1 ≥ 17 mm ✓;
  - pack− studs similar ✓;
  - LED board back face x 165.9 to bus_mod_in (x 152) 13.9 mm, to strap 14.4 mm, header box ≥ 22 mm ✓.

  They pass, but no automatic check covers them (m4).
- Nylon screw head under deck 1 at (95.9, −26) sits 1.5 mm from the cell-6 + stud tip (z overlap 212.9–214.0). Nylon, so no electrical issue, but ⚠️ it depends on the unconfirmed 20 mm stud height (cells.md photo estimate 14 mm).

### Tool access
- `assembly-check.txt`: every socket path is clear (node A 18, 5191 M10 23.5, 2151 M10 23.5, 2151 studs 18, node B 18, strap top 18, foot 15).
- The Docan terminal nuts are checked with a 12 mm cylinder (nut bbox + 1). A real 10 mm deep socket is ≈ 14–15 mm OD ⚠️.
- By hand, the nearest obstacle to any terminal-nut socket is the pack+ riser, 13.8 mm from the cell-7 stud axis: 6.3 mm left at r 7.5 ✓. The pack− flange at y ≤ −48.5 is 15 mm from the cell-0 stud ✓. Tap heads are ≥ 18.6 mm away ✓.
- PASS, with the proxy noted (m4).

### Pass-11 fixes verified
- M1 reliefs: pack+ 5.05 mm ✓ (margin 0.10), pack− 6.45 mm ✓.
- M2 holes near the bend: 11.05 / 10.6 mm ✓.
- M5: `bendcheck17` now probes the full relief depth (t + R + 0.5 = 4.945 mm vs SCS 4.953: equal within 0.01) and checks every feature against the 8 mm rule ✓.
- m1 (stale DFM labels): **not fixed** (m3).

## 3. Findings

### BLOCKER
None found against SendCutSend's published copper rules.

### MAJOR

**M1. Copper M3 tap holes are drawn Ø2.50; SendCutSend wants M3 modelled at Ø2.60 (0.102″) for sheet metal.** (5 holes: bus_A/B/C, bus_pack_pos T5, bus_pack_neg T1.)
- SCS: "Model your hole at the size listed below for the tap you want. We automatically resize…". Its table lists M2.5 at 2.11 and M3 at 2.60. A 2.50 hole matches neither, so the uploader may not offer M3, or may reject the part.
- 2.5 mm is the hand-tap drill for M3, so the parts are still usable if tapped by hand.
- **Fix:** Ø2.60 in `tower17.busbars()`, `bay17.pack_straps()` and `flats17.copper_flats()` (`Circle(1.25)` → 1.30), then re-run flats and the webs (bus web 3.75 → 3.70 ✓). Also add a tap-size check to `bendcheck17`/`flats17`.
- Same issue elsewhere: "Fan taps Ø2.5" (D49) on aluminium. Check that table too.

**M2. Ø6.6 round holes on 4-stud series bars vs cell-stack pitch tolerance and swelling. No analysis in the repo.**
- bus_A/B/C each land on 4 welded M6 studs over 110.9 mm. Ø6.6 on M6 leaves ≈ ±0.3 mm per hole.
- The stud pitch depends on 3 cell thicknesses + Mylar + Docan weld position. EVE's thickness tolerance is not recorded in `cells.md` ⚠️.
- At ±0.5 mm per cell (typical prismatic LFP, unverified), 3 pitches give ±0.9 mm RSS, ±1.5 mm worst case. The bars may not drop on.
- In service the rear floats 2.85 mm for swelling. `neg_strap_growth.txt` covers only the − riser, not the series bars with round holes.
- **Fix (pick one):**
  - (a) slot all but one hole per bar along x (6.6 × 9.6 obround; web to the edge stays 9 mm ✓, SCS cuts it at no extra cost);
  - (b) measure the stud pitch on the received Docan cells, clamped, before ordering copper.

  (a) is cheap and also takes up swelling.

**M3. Rigid copper bridges two separately located datums: no tolerance stack anywhere.**
- The strap and the Tesla shunt each tie a cell-referenced flange to a deck-referenced bay plate.
  - Z-strap: its top sits on the MRBF on the 5191 on the bus_pack_pos flange. That flange is not over the bay plate (plate notched/cut there); it hangs on the 50 mm Z riser off cells 7–8. The strap foot sits on bus_mod_in, on the G10 bay plate, on nylon standoffs, on deck 1, on standoffs, on the end plates.
  - Shunt: node A on the bus_pack_neg flange (also unsupported; plate cut at x −151…−111), node B on bus_mod_neg (plate).
- The chain, using SCS's own numbers where they exist:
  - 4 copper bends × ±0.015″ bend-to-edge (+0.015″ per additional bend);
  - copper and G10 thickness ±0.008″ … ±10 % ⚠️;
  - cell height ⚠️;
  - standoffs.

  That is ≈ ±1.4 mm RSS, ≈ ±3–4 mm worst case, vertically. Horizontally: ±0.76 mm per Z, plus ±1° × 50 mm riser = ±0.87 mm, against hole float of ±0.2 (foot Ø6.4 on M6) and ±0.33 (Ø8.6 on 5/16″).
- The Z bars are very stiff in z: about 8 kN/mm at the 5191 hole, from cantilever estimates. Tightening the strap nuts closes any gap by loading the MRBF body, the 5191 and the cell-7/8 terminals; on the − side, the Tesla shunt and its sense PCB.
- **Fix:**
  - design the strap joggle and the shunt node-B seat 1.0–1.5 mm "low" and close the gap at assembly with tinned-copper shim washers (catalog);
  - slot the strap foot hole along y (Ø6.4 → 6.4 × 9 obround; 13.3 mm from bend 1 leaves ≥ 8 ✓);
  - write a measure-and-shim step into the README order.

  Alternative: a catalog flexible laminated or braided link (+1 bought part, removes the stack). Either way, add a tolerance-stack note to `docs/structure.md`.

**M4. Bend direction and handedness are not documented for the three bent copper parts.**
- SCS gets 2D DXFs; you set each bend's direction in their 3D preview at checkout. All three Zs have asymmetric flats (pack+ strip offset in x; pack− tongue; strap pad on −x). Picking the wrong direction on either bend makes a **mirror-image part**.
- There is no per-part STEP and no direction note in `bom.md` or the README.
- **Fix:** export a per-part bent STEP for bus_pack_pos, bus_pack_neg and strap_main and upload those, or add a direction table and picture per part ("bend 1 up 90°, bend 2 down 90°, viewed from the DXF top") to the order doc.

**M5. The Z-strap (15 mm), and to a lesser degree bus_mod_in (18.7) and bus_mod_pos (20), are undersized for 215 A continuous by the usual busbar tables; `v16-calcs.txt` is stale.**
- `v16-calcs.txt` uses 60.3 mm² (3.6 A/mm²) for the strap and 44.4 mm² for the in-bar. The DXFs give 47.6 mm² (4.5 A/mm²) and 59.4 mm².
- DIN 43671 bare-copper ratings (from memory ⚠️, not re-read): 15 × 3 ≈ 160–170 A, 20 × 3 ≈ 200–205 A, 25 × 3 ≈ 245 A, for a 30 K rise at 35 °C ambient. At 215 A inside a closed box with a 400 W inverter, the strap could run ≈ 45–50 K over the box air, right next to the MRBF.
- Burst is fine (≈ 17 K adiabatic over 30 s at 500 A).
- **Fix:** widen the strap and the in-bar column toward +x to x 155:
  - strap 18.5 mm → 58.7 mm², 3.7 A/mm²;
  - LED board (node A) stays 10.9 mm away, ≥ 10 ✓;
  - the footprint is x ±156;
  - re-run clearance (mains lead w_a1 is 6.4 mm from the strap today).

  Otherwise accept it after a bench temperature test at 175 A. Either way, update `v16-calcs.txt`.

### MINOR

- **m1. bus_pack_pos relief depth margin is 0.10 mm** (5.05 vs 4.95). Cut tolerance is ±0.13 mm, and SCS may measure from the strip edge (y −21; then only 3.2 mm). Deepen `PP_RD` to 4.5 mm (root at y −25.5, 6.35 past the bend line). Webs then: relief corner to the cell-7 hole edge ≈ 5.1 mm, to the T5 tap edge (Ø2.6) ≈ 4.9 mm ✓.
- **m2. strap_main foot: the flat (y0 −18.0) is 1.2 mm longer than the 3D model (−16.8).** In reality the foot end sits 1.6 mm from the GV14 housing, not 2.8. Make `bay17` use −18.0 (or flats −16.8) so the interference check sees the real part.
- **m3. DFM_report labels are stale (pass-11 m1, not fixed):**
  - "pack Z joggle height 59.0" is Z_P1 − Z_BB; the real offset is 52.6 mm, bend-to-bend 53.75;
  - "riser flange pos 27, neg 32" is hard-coded (`130 - 103`, `147.5 - 115`); actual 25.1 / 28.6;
  - "5191 hole edge 8.0 mm from the bend centre" is measured from the bend-2 tangent; it is 9.9 mm from the bend line.
- **m4. Check coverage:**
  - `clearance_v17` omits the Docan studs and nuts, the M3 tap heads and the LED board (node A) from POS/NEG;
  - `assembly_v17` sizes the terminal-nut socket at 12 mm (real 10 mm deep socket ≈ 14–15 mm);
  - `bendcheck17` does not check tap-hole size (M1), min flange, joggle range, recessed-bend width/gap, or bend direction (M4).

  All pass by hand today.
- **m5. Finish:** SCS offers no plating on .125 copper (only .187/.250), so every joint is bare C110. Deburring needs ≥ 1 × 3″: bus_A/B/C (0.984″ wide), bus_mod_in, bus_mod_neg are under it. Order **tumbling** (all copper parts fit 0.5 × 1.5 to 4 × 7″) or hand-deburr. Add contact compound (e.g. NO-OX-ID) and the joint-cleaning step to the BOM/README.
- **m6. BOM:**
  - bent copper (pack±, strap) is still priced flat ("re-quote bent") and taps are not priced;
  - `bom.md` lists the M3 flex taps as 5 in one table and 6 in the other (`tap_pts()` has 5).

  The SCS subtotal ([SCS price] vs $2,000) has unknown copper bend and tap fees in it.
- **m7.** SB175 D-hole flat orientation (+y) is unconfirmed (bay17 note). Check on a real 180BBS before cutting bus_mod_pos/neg.

## 4. Not verified
- **SendCutSend's live uploader** was not run on any copper DXF. Pass-11 also left this open, and mech-process item 5 requires it. It is the decider for: the pack− recessed bend (N1); whether Ø2.5 tap holes get offered M3 (M1); whether the relief is measured from the bend line (m1); and bent-copper and tap prices. Upload all 9 parts (3 bent) and read the warnings.
- EVE LF105 thickness tolerance and Docan stud weld position tolerance (M2); Docan stud height (20 mm assumed, photo says ≈ 14).
- Tolerances of the cell height, G10 thickness and nylon standoffs, and the Blue Sea 5191 / MRBF stack heights (M3).
- DIN 43671 ampacities (from memory) and the box air temperature (M5).
- Blue Sea 5191 tab width (in the model, the tab overhangs the 24 mm flange by 1 mm at x 133 and runs 12 mm past the flange end at y 8; seating not checked), Tesla shunt dimensions, SB175 D-hole orientation.
- Whether SCS bends a recessed Z where the tongue bridges the V-die without distorting the strip near the slot root (published rules say yes).
