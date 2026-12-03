# Audit: SendCutSend sheet parts except copper (v17-audit-base, 41f2d10)

**Reviewer:** independent; I did not write this design.
**Date:** 2026-12-03.
**Scope:** body_half_A/B, lid, chg_bracket, plate_front/rear, module_endplate, deck1, deck2, g10_bay, g10_floor, mylar_cap, mylar_spacer, diffuser_f, pipe_f.

**Method**
- I measured every DXF in `versions/v17-option-d/scs_dxf/` independently (ezdxf + shapely). My scripts measure hole centre to outline, to other cuts and to bend lines, plus outline vertices near bends. They are in `/tmp/claude-1001/rev/meas.py` and `gap.py`.
- I ran `bendcheck17.py` (PASS) and `fasteners17.py` (PASS).
- I read `flats17.py`, the relevant parts of `tower17.py`, `DFM_report.txt`, `docs/bom.md`, `docs/enclosure.md` and the full_run log (OVERALL PASS).
- No CAD build was run.

## SendCutSend rules used (live pages, read 2026-12-03)

| Rule | Value | Page |
|---|---|---|
| 5052 .063: K / effective R / BD90 / die / min flange @90° / corner relief from bend line / relief depth | .42 / .035″ / .096″ / .472″ / **.303″ (7.70 mm)** / .030″ / **.118″ (3.0 mm)** | sendcutsend.com/bending-calculator/ |
| Features near a bend | "keep cut features at least ½ the die width away from the centerline of each bend" (.063: 6.0 mm) | /guidelines/bending/ |
| Bending part size / bend length / angle | flat .375×1.5″ to 30×44″; bend length 16–44″ by thickness; max 130° | /guidelines/bending/ |
| U-channel | base ≥ 2× flange | /guidelines/bending/ |
| Bend tolerances | bend-to-edge ±.015″, **each additional bend adds ≥ .015″**; angle **±1°** (≤ 24″ bends) | /guidelines/bending/ |
| Laser min hole | ≥ 50 % of thickness | /guidelines/sheet-cutting/ |
| Waterjet (G10) min hole / min inside radius | .070″ / .032″; ±.009″ | /guidelines/sheet-cutting/, /materials/g10-fr4/ |
| G10 thicknesses / colour | .063, .125, .187, .250, .375, .500 (no .093); black only | /materials/g10-fr4/ |
| Mylar clear | .005″ and .010″, laser ±.009″, min part .5×.5″, holes < .040″ may not stay round, no services | /materials/mylar-clear/ |
| Tapping | 5052 .063–.500″; hole drawn M3 2.60, M4 3.41 mm (auto-resized); centre ≥ tap hole/2 + material min tap-to-edge; ≥ ½ die from bend; depth ≤ 3×D; part ≥ 1×1.5″ | /services/tapping/ |
| Hardware | S-M3-0: H .168″, min sheet .031″, K/N **.250″ (6.35 mm)**, Al .040–.500″. S-M4-0: H .212″, K .272″ (6.9 mm). Distance from bend = BA/2 + N. **Installed before powder coat; hardware capped/plugged.** Part ≥ 1×1.5″ | /services/hardware/, /guidelines/hardware/catalog/ |
| Powder coat | part 1×3″ to 30×36″, .048–.750″; Gloss Red = RAL 3002 90 % gloss; adds **.002–.005″ per side**; "**Tapped holes are not plugged before coating; expect to chase threads after**"; hanging hole ≥ .063″; no masking service described | /services/powder-coating/ |
| Countersinking | ≥ .125″ only (so none possible on .063 parts) | /services/countersinking/ |

Values I could not read are left as ⚠️ in the table below:
- the material spec tables are script-loaded pop-ups (min bridge, hole-to-edge, tap hole-to-edge for 5052, 6061 and G10);
- the 5052 .063 hole-to-bend column.

## Per-part table

| Part | Material / thk / finish | Checks done | Result | Evidence |
|---|---|---|---|---|
| body_half_A | 5052 .063, Gloss Red, 8 M4 taps, 3 S-M3-0 | flat size; flange lengths; bend-to-bend; hole/tap/PEM to edge and bend; reliefs; outline features near bends; coat interaction; tolerance stack | **⚠️ / MAJOR** | Flat 421.7×434.6 (≤ 30×44″ ✓); bend length 341 mm ✓. Four 30° long bends; flats 89.6 / 13.7 / 13.7 / 307.4 / 7.03 (lip OML 7.70 = SCS .303″, **0 margin**). Tab taps Ø3.3 (SCS 3.41): centre 4.00 from tab edge → **2.30 mm ligament**; centre 7.92 from tab bend → edge 6.2 ≥ 6.0 ✓. PEM Ø4.25: 17.5 to edge, 10.06 to lip bend (need 0.41 + 6.35 = 6.76) ✓. **Top-tab relief notch 2.53 mm from the lip bend centreline (rule 6.0), both ends (F1)**. Coat in taps (F3). |
| body_half_B | same, 6 M4 taps, 3 S-M3-0 | same | **⚠️ / MAJOR** | Identical numbers (notch 2.53 mm from lip bend at y 379.1). The bom row says "6 M4 taps NOT added" to the quote. |
| lid | 5052 .063, Gloss Red, 4 S-M3-0 | same + 2:1 U rule | **⚠️ / MAJOR** | 340.2×236.5; skirt flats 20.8 ✓; U base 135 ≥ 2×42 ✓. PEM centre to connector cutout **7.00** (≥ 6.35 ✓), to bend 26 ✓. M3 holes Ø3.4: 10.3 to edge, 10.9 to bend ✓. Cutouts 6.55 (outlet) and 7.35 (SB175) from bends ≥ 6.0 ✓. **Lid gap 0.2 mm/side vs coat and bend tolerance (F2)**; Ø3.4 holes vs tolerance (F5); not bonded to PE (F4). |
| chg_bracket ×2 | 5052 .063, bare | part ≥ .375×1.5″; flange; hole to bend | **PASS** | 14×38.97 (min 9.5×38.1, 0.87 mm margin) ✓. Flanges 22 / 19.5 OML ≥ 7.7 ✓. Hole edges 8.0 and 10.5 from the bend ≥ ½ die 6.0 ✓ (closes the DFM "⚠️ unread"). Too small to powder-coat (1×3″ min): keep it bare. |
| plate_front | 6061 .125, bare | holes ≥ 50 % t; web; hole float vs mating tabs | **⚠️ MAJOR** | 618 × Ø4.8, 7 × Ø4.5 M4. Least web 2.6. **Ø4.5 holes give ±0.25 mm float against tab taps placed through 3–4 bends (±1.1 mm) (F5).** |
| plate_rear | 6061 .125, bare | same | **⚠️** | Ø6.1 fan grid to Ø4.8 web **1.68 mm** (0.53 t; SCS min bridge unread); the source itself flags it ⚠️. Float issue as front. |
| module_endplate ×2 | 6061 .313, bare, 4 M3 taps | holes; taps vs thickness | **⚠️ MAJOR (unverified)** | Ø6.5 rod holes 7.0 centre to edge (web 3.75). **M3 taps (Ø2.5) in 7.95 mm: laser min hole is 50 % t = 3.97 mm, and SCS tapping of M3 in 6061 .313 is not confirmed.** The 11-30 quote lists "feet, rail slots", not taps (F6). |
| deck1 | G10 .250 (black) | stock; min hole .070″; edge webs | **⚠️** | Ø4.3 centre 4.08 to edge → **web 1.93 (e/d 0.95)**. Rectangular cut 2.12 to edge. The "SCS ≥ 1.9" in tower17.py:825 has no source (F7). |
| deck2 | G10 .125 | same | **⚠️ MAJOR** | Ø3.4 centre **3.40** from edge (web 1.70, e/d 1.0); Ø4.4 (M4 to posts, carries the inverter) 4.0 (web 1.8); Ø3.8 3.8; Ø3.2 3.6 (F7). |
| g10_bay | G10 .125 | same + hex pockets | **⚠️ MAJOR** | Hex pockets M6 / M8 / M10 sized AF + 0.5. Waterjet R .032″ shrinks the corners by 0.13 mm, and heads still fit (M10 corner 9.40 vs head ≤ 8.9) ✓. **M6 foot-bolt hex pocket 1.75 mm from the outline: it reacts the nut torque (F8).** Ø4.4 web 2.4 ✓. |
| g10_floor | G10 .125 | same | ⚠️ minor | Key slots 2.30 mm to edge; Ø4.5 9.5 ✓. |
| mylar_cap | Mylar .010 | stock; size; holes | **PASS** | 293.7×130.4 ✓; Ø18.6 and 12×24 cuts ≫ .040″ ✓; hand-folded, no SCS service ✓. |
| mylar_spacer ×9 | Mylar .010 | stock; size | **PASS** | 130.3×195.5, no holes ✓. |
| diffuser_f | white acrylic .118 | holes; web | PASS ⚠️ | Ø3.4 ✓; web 1.85. Acrylic stock not re-read today. |
| pipe_f | clear acrylic .118 | size | PASS ⚠️ | 8.8×154.6, plain outline. |

## Findings

### MAJOR

**F1. Outline features inside a bend zone are never checked: the top-tab relief notch sits 2.53 mm from the lip bend (rule 6.0 mm), at 4 places.**
- Where: body_half_A (bend y 427.14) and body_half_B (y 379.14). The notch vertices are at x −160.26 and 170.0, 2.53 and 3.33 mm from the bend line.
- Why it was missed: `bendcheck17.py` checks only *inner loops* against bend lines, and `flats17.check()` checks only holes with xr < x < xf (it skips the tab holes too).
- Consequence: the last ≈ 5.5 mm of the lip bend at each end distorts, the 2.5 mm ligament tears or flares, and the already-formed 14 mm top tab sits inside the lip's V-die (half-width 6.0 mm). That is a tool collision unless SCS bends the lip first and the tab last with segmented tooling. No check covers bend sequence.
- Fix:
  - move the top tab down so the tab edge + 0.8 relief is ≥ 6.0 mm from the lip bend centreline (≈ 3.5 mm lower, check the PE screw z);
  - or end the lip short of the tab: cut the lip back ≥ 6 mm at each end with a relief per SCS .118″ depth.
  - Add an outline-vertex-near-bend rule to bendcheck. `gap.py` shows the test: outline vertices within ½ die of a bend line, inside its span.

**F2. Lid-to-body gap 0.2 mm per side is below the coat build-up and SCS bend tolerance.**
- WL = W + 2(T + 0.2).
- Powder coat adds .002–.005″ per side, on both the lid inside and the wall outside: **0.10–0.25 mm of the 0.20 mm gap is used up.**
- Wall position at the lid comes through 3 bends: ±(.015 + .015 + .015)″ = **±1.1 mm**.
- ±1° angle over a 307 mm wall = **±5.4 mm** at the top. The front and rear plates fix the ends; mid-span depends on the lid pushing the walls in.
- The lip's 30° lead-in helps, but the skirt will scrape through the gloss coat or not go on at all.
- Fix: LID_GAP ≥ 0.8–1.0 mm per side, and make the 6 lid screws pull the walls to the lid. Re-run clearance and interference afterwards.

**F3. 14 M4 tapped holes in 1.6 mm coated tabs (8 in A, 6 in B).**
- SCS does not plug tapped holes before coating ("chase threads after").
- 1.6 mm of 5052 gives ≈ 2.3 threads of M4. Stripping estimate: ≈ π·3.24·1.6·0.75 ≈ 12 mm² × ~140 MPa ⚠️ handbook ≈ **1.7 kN**, against ~4–5 kN preload for a fully torqued M4 8.8. Chasing coat out of 2 threads by hand strips some of them.
- Ligament from the tap to the tab edge is **2.30 mm** (SCS tap hole 3.41 in an 8 mm tab). SCS's tap-to-edge value for .063 was not readable.
- **docs/bom.md is internally inconsistent:** line 87 says "PEM nuts in the body", but the model (TAB_TAP) and bom line 9 say taps. The B quote has no taps.
- Fix, in order of preference:
  - (a) SCS S-M3-0 clinch nuts in the tabs (capped during coating, full 3 mm-class thread). This needs K ≥ 6.35 mm from the hole centre, so the tab must be ≥ 12.7 mm wide. That conflicts with F1 for the top tab, so solve both together.
  - (b) Keep the taps, chase every thread with a hand tap after coating, write a torque limit (≈ 1 N·m ⚠️) in the assembly README, and add the taps to the quotes.

**F4. No designed PE bond for the coated parts; SCS offers no masking.**
- The PE lug is on the front +y plate screw. The plates are bare, but the plate-to-body path runs through coated tab faces and coated tap threads (F3).
- The lid, which carries the IEC inlet and the NEMA 5-15 outlet, is joined only through M3 screw heads on coat and Ø3.4 coated holes. The S-M3-0 threads are clean, but the lid side is not.
- So the body halves and the lid are not reliably earthed. enclosure.md already suspects this (⚠️ masking).
- Fix: one SCS flush stud per coated part (lid, half A, half B), capped during coating, carrying a ring lug + internal-tooth washer + nut and a green/yellow jumper to the PE lug. Or serrated-flange screws at every lid and plate screw. Then run a bench bond test (25 A, < 0.1 Ω ⚠️ check the clause in the applicable standard).
- Note: "Flush stud M3/M4 .236" is listed in the SCS catalog. Its spec (hole, K) was not readable.

**F5. Clearance holes too tight for SCS bent-part tolerances.**
- Plates: Ø4.5 holes for M4 into tab taps. Lid: Ø3.4 holes for M3 into body PEMs.
- Float is ±0.25 and ±0.2 mm. The mating features sit after 2–4 bends (±0.76–1.5 mm) and ±1° angles.
- Twelve plate screws and six lid screws will not all start. Hand-drilling after coating damages the finish.
- Fix:
  - plates: Ø5.5 holes (web to the grid becomes 5.38 − 2.75 = 2.63 mm ✓) with M4 washers under the button heads;
  - lid skirt: Ø4.5 or vertical obrounds 3.4 × 5.5, with washers.

**F6. M3 taps in module_endplate (6061 .313, drawn Ø2.5) are not confirmed as an SCS offer.**
- Laser min hole for 7.95 mm is 3.97 mm (50 % t), above the M3 tap drill.
- The live quote (2026-11-30) lists no taps.
- Fix: add the taps to the live quote. If SCS refuses, use M5 taps (4.2 mm hole), or through holes with nuts, or tap by hand.

**F7. G10 edge distances: e/d ≈ 1.0 on load-carrying screws, and the web rules are unsourced.**
- deck2: Ø3.4 at 3.40 mm, Ø4.4 at 4.0 mm (web 1.7–1.8).
- deck1: Ø4.3 at 4.08 mm (web 1.93).
- The `WEB` values in flats17 (1.9 / 1.6 / 1.55 / 1.5 / 2.0) cite no SCS table: they look like ½·t heuristics. Waterjet piercing near a 1.7 mm edge risks delamination, and screw clamp-up splits thin G10 ligaments.
- Fix: where layout allows, e ≥ 1.5 d (Ø4.4 → centre 6.6 mm from the edge). Otherwise confirm on the SCS upload (instant-quote DFM warnings) and add a washer under every screw on G10.

**F8. g10_bay M6 foot-bolt hex pocket is 1.75 mm from the outline and is the anti-rotation for nut_foot.**
- Shear-out estimate: 2 × 1.75 × 3.175 mm × ~100 MPa ⚠️ ≈ 1.1 kN, against an M6 nut torque of ~6–8 N·m ⚠️ reacted at the hex flats (several kN of corner force).
- Fix: move the pocket ≥ 4 mm from the edge or widen the plate locally. Otherwise the assembly README must say to hold the bolt with a wrench (it is under the plate, so not accessible: prefer moving it).

### MINOR

- **M1. Stale lip-flange threshold.** `MIN_FLAT_FLANGE = 0.255″` in the flats17 check, but SCS now says .303″ OML. LIP_L 7.7 meets .303 with 0 margin. Use ≥ 8.0 OML for margin, or confirm that SCS accepts 7.7 on a 30° bend in the quote.
- **M2. BD mismatch.** SCS BD90 .096″ (2.438 mm) vs .0994″ (2.526) from K .42 / R .035. That is 0.09 mm per 90° and ≈ 0.03 mm per 30° bend, well inside SCS's ±.015″. No action, but the DFM report quotes BA, not SCS's BD.
- **M3. 8 mm-long tab bends.** 8 mm tab bends at the ends of a 341 mm part with 4 long bends: bend sequence and tooling access not verified. SCS publishes no minimum bend length. Upload the body halves and read the quote's bend validation.
- **M4. Coated cutouts and snap-in parts.** Lid cutouts lose 0.1–0.25 mm to coat, and the panel grows to 1.7–1.85 mm thick. Check the C14 / NEMA / Ø19.4 button snap-in panel ranges once those parts are picked (all still "TBD"/⚠️).
- **M5. Quotes stale.** The lid (4 PEM), body A (8 taps, 3 PEM), body B (6 taps not added, 3 PEM) and module_endplate (taps) quotes do not include their hardware and taps. SCS's DFM may flag F3, F6 or F1 only once these are added. Re-quote before ordering; this also affects the $2,000 cap.
- **M6. Thin webs.** plate_rear fan-grid web 1.68 mm (0.53 t) and g10_floor key slots 2.30 mm from the edge: thin but probably cuttable. Confirm on upload.
- **M7. Mislabelled DFM line.** The DFM report line "closest hole edge to a bend centre line 7.9 mm" is the PEM hole; the tab taps are excluded there. They are 6.2 mm (bendcheck covers them).
- **M8. Mylar grade.** Mylar clear .010 is plain PET, not a flame-rated grade. Outside the manufacturability scope; note it for the cell-insulation review.

## Gaps in the automated checks (proven where marked)

1. **bendcheck17** ignores outline features (notches, tab edges) near other bends. **Proven by F1:** 2.53 mm vs 6.0, passes.
2. **fasteners17** matches diameters only, with ±0.06 tolerance, and has no process rules.
   - **Proven:** body_half Ø4.25 S-M3-0 holes pass as "M4 clearance" because the body rows have no clinch row.
   - It does not check: PEM K/N to edge and bend; tap-to-edge; tap feasibility vs thickness (module_endplate Ø2.5 in 7.95 mm passes); coat on taps.
3. **flats17 check()**
   - Excludes tab holes.
   - Has no web/break-out rule for bent parts (`edge_rules` covers only the KIND list, not body/lid/chg_bracket).
   - The web thresholds are unsourced.
   - The flat is generated from the same `half_oml` / `lid_oml` that builds the 3D, so flat-vs-3D agreement holds by construction and is not checked independently. SCS will unfold with its own BD.
4. **No check of:**
   - tolerance stack (F2, F5);
   - powder-coat build-up on fits, threads and bonds (F2–F4);
   - bend sequence and tool collision (F1, M3);
   - service minimum part sizes (all pass today; chg_bracket must stay uncoated);
   - PE bonding through finishes (F4).

## Not verified

- SCS per-thickness spec pop-ups (script-loaded): min bridge and hole-to-edge for 5052 .063, 6061 .125/.313, G10 .125/.250; tap hole-to-edge for .063; the 5052 hole-to-bend column.
- Whether SCS takes bent parts from DXF + bend lines or requires a STEP (if a STEP, SCS's unfold replaces ours).
- G10 .125 stock status today (earlier noted out of stock; quotes since 11-30 suggest it is back).
- Acrylic white/clear .118 stock today.
- SCS flush-stud spec; 6061 .313 tap offer; the S-M3-0 N value (the catalog column reads "K or N").
- No live SCS upload was done in this review. Uploading body_half_A/B, lid and module_endplate with all taps and hardware is the cheapest way to close F1, F3, F6, M3 and M5.
