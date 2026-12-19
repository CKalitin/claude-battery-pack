> **Correction (2026-12-04, skills review M3):** M1 below says coat is "0.10–0.25 per side". SCS coat is .002–.005 in = 0.05–0.13 mm **per side**, so the hole closes 0.10–0.26 mm on its diameter: Ø3.5 finishes Ø3.24–3.40 (not Ø3.0–3.3), Ø4.0 finishes Ø3.74–3.90. The Ø4.0 fix still stands. The rest of this review is unchanged.

# Review: rear-mount C14 inlet (Schurter 6100-3, 3-144-633), tag v17-rear-inlet

Reviewer: independent (did not write it). 2026-12-03. Read only: no CAD build, no repo edits.
Inputs: `git diff master...v17-rear-inlet -- cad/`, lid.dxf on the tag, docs/reviews/mains-solder-options-2026-12-03.md, rear-inlet-run.log, STLs in cad/out_tower17/stl (21:44, inlet bounds y −16…34 = rear-inlet model ✓).
Sources: Schurter typ_6100-3.pdf, created 2025-10-01 (fetched and read myself, p.1 ratings, p.3 drawing, p.4 order table); DigiKey ProductInformation V4, 2026-12-03.

## Verdict
**No BLOCKER. Better than having Chris solder the 6162.0005 (item 6). Fix 3 MAJORs before release:** lid holes too small once coated, the fastener stack isn't settled (screw length disagrees, and a nyloc can use up the 0.5 Nm limit), and the docs, BOM and cable drawings still describe the snap-in inlet.

---

## MAJOR

### M1: Ø3.5 lid holes leave no room after powder coat
- DXF: 2 × Ø3.5 at (146.7, s 107.87 / 147.87), i.e. y −11 / +29. Same as the flange's own Ø3.5 holes.
- Coat on the hole wall is 0.10–0.25 per side (the repo's own lid rule M1), so the hole finishes at **Ø3.0–3.3**. An M3 major diameter is 2.87–2.98.
- Stacked against that: flange pitch **40 ± 0.2** (Schurter p.3) and the SCS laser hole position.
- Worst case, the screw won't pass without drilling through the coat. That leaves bare aluminium and chips beside the mains cut-out.
- The repo already cuts other lid M3 holes at 4.30 and 4.5.
- **Fix:** Ø4.0 holes, which coat down to 3.5–3.8. Webs become 3.6 mm to the inlet cut-out and 6.6 mm to the outlet cut-out, both still fine. A Ø5.7 ISO 7380 head still covers a 4.0 hole; use a flanged button head (ISO 7380-2) if you want more bearing on the coat. Update `fasteners17.py` "M3 inlet flange" to match.

### M2: Fastener stack is inconsistent, and a nyloc can hit the 0.5 Nm limit
- **Length.** The research doc says **M3 × 8**; `tower17.py:413` models **M3 × 12**.
  - Grip under the head: lid 1.6 + coat 0.2–0.5 + flange **2.5** (drawing) + washer 0.5 + DIN 985 nut 4.0 = **8.8–9.1 mm**.
  - An M3 × 8 doesn't reach the nyloc's nylon ring, so it doesn't lock. **M3 × 10 is the minimum** (≈ 1 mm out, 2 threads). M3 × 12 is fine: tip at z ≈ 327, 19 mm from the GV14 (vtk).
- **Torque.** Schurter gives **max 0.5 Nm** (p.1).
  - ISO 2320's maximum first-on prevailing torque for an M3 all-metal/nyloc nut is ≈ 0.4 Nm ⚠️ (from memory, not re-read). Most of the allowance can go on running the nut down before it clamps.
  - So Chris either over-torques the plastic flange or stops short with no real clamp.
- **Fix:** follow Schurter's own hardware, which is **spring washer + nut** (p.3 assembly items 6 and 7): ISO 7380 M3 × 10 A2 black + DIN 125 washer + DIN 127/ISO 10673 spring washer + DIN 934 nut, at **0.4 Nm**. If you keep the nyloc, write "0.45 Nm max *total*, torque driver" in the README.
  - Put the chosen stack, with quantities, in the BOM. **Neither BOM file on the tag has it.**

### M3: The branch changes the model only; every document still describes the snap-in
On the tag, these still say Schurter 6162.0005, with Chris soldering L/N/PE at lid assembly:
- `versions/v17-option-d/README.md:157` "Lid mains wiring order";
- `lanes/pcb/cables/README.md` C15 ("inlet not fitted"), C17 (inlet PE "Chris solders it"), and the bom.csv loose-part row;
- `docs/lid-parts.md`.

Changes needed:
- **C15 and C17 merge at the inlet.** The vendor solders C15 L/N *and* C17's inlet-PE lead to the same inlet, so C15 + C17 ship as one lid harness. C17's splice-side ends must follow.
- **Vendor hipot.** It covers L/N→PE on that whole assembly. Restore "hipot + pull test" on the drawing; rev O removed the pull test.
- **New lid order:**
  1. Lid upside down on the bench.
  2. Offer the inlet up from inside.
  3. 2 × M3 from outside, washers and nuts inside, 0.4 Nm.
  4. Snap the outlet in from outside and press its IDC tails.
  5. Ties.
  6. Plug the C13 into the charger, keeping the 150 mm loops.
  7. Close.
  8. 500 V IR test L/N→PE and PE continuity, as now.
- Re-cut lengths: the C15 inlet ends now finish on the 6100-3 eyelets, 23 mm deep against 20.7 before. The L/N run-out under the body changes by about 2 mm.
- pcb owns the cable files: message pcb.

---

## MINOR
1. **No drip seal.** The snap-in's flange lip covered its cut-out from above. Now there is an open **0.4–0.8 mm shadow gap** at the face. Behind it, the flange overlaps the cut-out by only **(23 − 21.3)/2 = 0.85 mm on the long sides**, unsealed against coat.
   - A spill on the lid can wick into the pack beside the L/N joints, with the GV14 15 mm away.
   - The pack isn't IP-rated and the rear grid is open, so this is only a note.
   - If wanted: Schurter's factory-gasket variant **6100.3100.32**. I didn't check whether it fits a rear mount, or its stock ⚠️.
2. **Crowding next to the outlet.** The +y button head (y 29, Ø5.7) sits **2.9 mm** from the outlet's front flange lip (vtk: screws_panel → panel_outlet_nema515 2.90 mm). It works, but looks cramped.
   - The holes have to lie on the inlet's long axis (y), and turning the inlet would put a hole 4 mm from the lid's front edge. Accept it, or move the outlet +1–2 mm in y if the facet-bend rule allows (its cut-out edge is 6.3 mm from the bend now: no room). **Accept.**
3. **Flange envelope.** The model's 50 × 25 × 3 box is conservative, and that's fine. The comment's ⚠️ can become ✓: the drawing gives **48 × 23, 2.5 thick, elongated-hex ends** (p.3).
4. **No lid in the web check.** The `flats` web check doesn't list the lid (run log l.172–186). I measured 3.85 mm by hand, against SCS's ~1 × t = 1.6 mm ⚠️ (SCS guideline from memory; the page wouldn't parse). Add the lid to the check.
5. **Inlet hole Ø hard-coded three times** (`tower17.lid`, `flats17.lid_flat`, `fasteners17`). Use one constant, or M1's change will drift.
6. **Stale text.**
   - `panel_screws()` docstring: "no panel screws: all lid parts snap in".
   - The CONNS inlet comment still carries three generations of 1061 notes.
   - `harness17` probably still names TIN1061 / 6162 ⚠️ (not checked).
7. **Nut tool access isn't in `assembly_v16`.**
   - It's a bench step, so by inspection: an M3 nut driver (≈ 8–9 mm OD) on the y −11 hole clears the rear housing (28 × 20.5 → y −5) by ≈ 2 mm, and the y +29 hole by more.
   - Alternatively, hold the nut with a 5.5 spanner and drive a 2 mm hex key from outside.

## NOTE
- **Accessible screws.** The button heads are accessible metal. Coat may isolate them from the lid PE. They are kept off live parts by the inlet's own insulating flange, ≥ 7 mm from the L/N joint envelope to the nut and screw (model), and this is Schurter's listed mounting. Acceptable; no extra bond.
- **The outlet is still a Chris-made mains joint** (C16 IDC tails), as the research doc says. This change doesn't fix that.
- **Hidden heads with PEM FH-M3 flush studs.** The hole C/L sits 5.6 mm from the inlet cut-out edge, under the repo's 6.35 rule and about at PEM's minimum ⚠️. Pressing the stud could also distort the 3.85 mm web. Not recommended.

---

## Verified OK
| Item | Evidence |
|---|---|
| Rear-side mounting is a listed mounting | p.3 note 2 "mounting from rear-side"; panel up to 8 mm (p.1) |
| Rear cut-out | 28.5 +0.2/0 × 21 +0.2/0, max R3 (p.3). DXF slot 136.05–157.35 × 113.47–142.27 = **21.3 (x) × 28.8 (along y)**, centred on (146.7, y 9). Sharp corners ≤ R3 ✓. After coat 20.8–21.1 × 28.3–28.6; body 19.5 × 27.5 still clears by ≥ 0.4/side ✓ |
| Hole pattern and orientation | 40 ± 0.2 pitch on the long (28.5) axis (p.3). DXF holes at y −11 / +29, the long axis along y. Model, DXF and drawing agree ✓ |
| Face proud of the lid | Front 2.5 beyond the flange front face; flange 2.5 (p.3 side view) → 2.5 − (1.6 + 2 × 0.1–0.25 coat) = **0.4–0.7 mm proud** (model 0.7) ✓ |
| Depth | E = 20.5 (solder) from the flange rear face + 2.5 flange = **23.0** below the lid inside face = model `d` ✓ |
| Terminals and ratings | 3-144-633 = screw, **solder 3.5 × 0.8**, IP40, class I (p.4). IEC 10 A / UL-CSA 15 A, 250 VAC; > 2 kVAC L–N and L/N–PE; UL94 V-0; UR E96454, VDE 40015595 (p.1–2). The charger draw is far below this ✓ |
| Stock and price | DigiKey API 2026-12-03: 3-144-633 **$2.73, 70 in stock, Active**; backup Qualtek 703W-00/06 **$1.08, 3,027, Active** ✓ |
| Webs and bends | Hole to inlet cut-out **3.85 mm**, to outlet cut-out **6.85 mm** (DXF). Nearest bend line (s 50.22 / 187.52) ≥ 55 mm away ✓. Lid stud hole (167.5, s 178.87) ≥ 37 mm from the y +29 hole; its own run-log check is unchanged (7.60 / 7.49 / 8.65) ✓ |
| Interference (vtk, mesh-to-mesh, box x 130–165, y −22…40, z 300–345) | Inlet to non-own parts: outlet 2.43, w_a3_pe_in 8.0, GV14 15.2, coax 22.3 (lid, own PE joint and w_a1_ac_in leads touch by design). Inlet screws and nuts: outlet 2.90, w_a3_pe_in 14.4, GV14 19.3. No contact ✓ |
| Mains ≥ 6 mm to LV / pack copper | clearance.txt on the tag: inlet to antenna **9.4**, coax 12.3; overall minimum 6.2 (outlet–LED board, unchanged); PASS ✓ |
| Assembly | From inside, nothing has to pass through the cut-out, so a vendor-finished C15 (inlet + C13) fits. The flange zone holds only the inlet. Step 16 (lid beside the pack, 150 mm loops) CLEAR ✓ |
| Model and run | Full-run log CLEAN; assembly OVERALL PASS; SCS total [SCS price] (+[SCS price] cut length) ✓ |

## Item 6: better than Chris soldering the 6162.0005?
**Yes, on every axis.**
- **Safety:** three hand-made mains solder joints at a lid eyelet (no hipot, no pull test) become zero. Vendor hipot plus pull test now covers the finished C15 + C17. It uses the same maker and UL file, and the maker's listed mounting.
- **Manufacturability:** the harness becomes a normal vendor build. Chris turns two screws. Lid change: a cut-out plus two holes, +$1.
- **Looks:** about even, slightly worse. Before: a raised snap-in lip and no screws. Now: a near-flush black face with a 0.4–0.8 mm shadow gap, plus two black Ø5.7 button heads 40 mm apart, one crowding the outlet lip (MINOR 2).

## Not verified
- ISO 2320 M3 prevailing torque (from memory) ⚠️; SCS 5052 .063 hole-to-edge minimum (page didn't parse) ⚠️.
- 6100-3 terminal positions behind the body (L/N/PE x/y): the joint envelope was reused from the 1061 model ⚠️. Check against the rear view when the part arrives.
- Gasket variant 6100.3100.32: fit and stock.
- Whether `harness17` / the cable doc rename TIN1061, and C15/C17 lengths after the 2.3 mm depth change.
- No render of the outside look; judged from geometry only.
