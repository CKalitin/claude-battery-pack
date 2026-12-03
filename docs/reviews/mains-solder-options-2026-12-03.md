# Lid mains inlet: keeping every mains joint vendor-made (lid review 4, B1)

2026-12-03, main-battery helper (Opus 5.5). Read-only research: no repo edits, no orders, no sign-ins, no browser tabs opened.
Prices and stock come from the DigiKey ProductInformation V4 API, read 2026-12-03 (USD, qty 1). ⚠️ marks a value I read off a drawing or took from memory rather than from a stated number.

## Conclusion

**Mount the inlet from inside the lid.** Use a screw-flange C14 that the maker approves for rear-side mounting: **Schurter 6100-3, 3-144-633** (solder terminals, $2.73, 70 in stock). The backup is **Qualtek 703W-00/06** ($1.08, 3,027 in stock).
- Nothing has to pass through the lid cut-out, so the vendor can build C15 complete: inlet soldered and booted, the C13 terminated, and hipot plus pull test on the finished assembly.
- Chris fits two M3 screws and plugs the C13 in. He makes no mains termination on the inlet.
- From outside, the inlet face sits almost flush in a plain rectangular hole, with two small M3 button heads 40 mm apart.
- The lid DXF needs a cut-out change and two Ø3.5 holes. The model check I ran is clear.

| Rank | Option | Mains joints Chris makes | Vendor hipot covers the inlet joints | New parts | Cost Δ | Lid / model change |
|---|---|---|---|---|---|---|
| **1** | **(a) Rear-mount screw-flange inlet, Schurter 3-144-633** | **none** (2 screws) | **yes**, whole C15 as built | screws 2 × M3 + nyloc + washers | ≈ +$0.7 ⚠️ | cut-out 28.5 × 21 (was 29.6 × 19.4), 2 × Ø3.5 holes at y ±20; body 23 mm deep (was 20.7) |
| 1b | (a) backup, Qualtek 703W-00/06 | none | yes | same | ≈ −$1.3 | cut-out 30.3 × 22.3 R5, 2 × Ø3.4 at ±20; ≈ 19.5 mm deep ⚠️ |
| 2 | (c) Inline 3-way connector (TE Universal Mate-N-Lok) between a vendor-built inlet pigtail and the vendor-built C13 lead | none (Chris mates 1 latch) | yes, each half separately | 1 housing pair + 6 crimps | ≈ +$2 | a ≈ 20 × 12 × 25 mm ⚠️ connector body in the pack, with 6 mm clearance; inlet stays snap-in |
| 3 | (b) Vendor solders the inlet; C13 end left open; Chris terminates the existing rewireable L-com C13 | 3 screw terminals + cord grip | inlet end only; the C13 end is checked only by Chris's 500 V IR test | none | $0 | none |
| 4 | Status quo (lid review 4 fix): Chris solders L/N/PE at the inlet | 3 solder joints + boots | no | none | $0 | none |

## Background (the problem)
- The current inlet is the Schurter 1061 6162.0005, a snap-in with solder eyelets. It enters the lid cut-out (19.7 × 29.9 mm in the DXF) **from the front**.
- C15's far end is the L-com ACPWRC-C13LR right-angle C13, 36 × 26 × 22 mm as modelled (`cad/harness17.py:169`). Its smallest side is wider than the cut-out's short side, so a vendor-finished C15 cannot be threaded through.
- The lid review 4 fallback has Chris solder L/N/PE. That puts three mains joints outside the vendor's hipot and breaks harness rule W1. Chris approved hand-soldering board parts; mains harness joints were not part of that approval.

---

## (a) C14 inlet mounted from inside the lid: RANK 1

### Candidates (DigiKey parametric sweep, IEC 320-C14, unfiltered, "Front or Rear Side Mount")
| Part | Maker doc | Terminals | UL/CSA | Price / stock 2026-12-03 | Verdict |
|---|---|---|---|---|---|
| **Schurter 3-144-633** (6100-3) | typ_6100-3.pdf, dated 01.10.2025 ✓ | solder 3.5 × 0.8 | 15 A / 250 VAC; UR E96454, VDE 40015595, CCC ✓ | **$2.73, 70** (DigiKey 486-3-144-633-ND) | **Chosen.** Same maker and UL file as the 1061 already vetted. Current datasheet. Rated for IEC 60335-1 unattended use (glow wire) |
| **Qualtek 703W-00/06** | drawing 703w0006 rev C, 08-28-2008 ✓ | solder eyelet | UL/CSA 15 A / 250 VAC, VDE 10 A ✓ | **$1.08, 3,027** (Q334-ND) | **Backup.** Tighter rear cut-out fit (0.15 mm gap) and ≈ 3.5 mm shallower, but an older drawing with no UL file number on it |
| Adam Tech IEC-A-3 | not read | solder eyelet | DigiKey: not checked | $0.95, 3,724 | Not tried further: datasheet not read |
| Switchcraft EAC309X | not read | solder eyelet | — | $4.36, 1,167 | Not tried: no advantage |
| Bulgin PX0580/28 | not read | solder | — | $4.42, 194 | Not tried: no advantage |
| Schurter 3-144-632 / Qualtek 703W-00/04 (6.3 QC) | as above | 6.3 QC | 15 A | $2.73 / $1.14 | Lost. The vendor can solder now, and a straight FASTON adds ≈ 22 mm of depth (23.5 + 21.7 → z ≈ 292) |
| Schurter 6200.22, Qualtek 719W (fused) | — | — | — | — | Lost: a fuse the charger doesn't need ("best part is no part") |

No unfiltered C14 that snaps in **from the rear** turned up in the sweep. Every rear-mount option is a screw flange.

### Schurter 6100-3 (3-144-633): numbers from typ_6100-3.pdf (01.10.2025), page 3
- Flange 48 × 23 mm, 2.5 mm thick. Holes Ø3.5 for M3, at **40 ± 0.2** mm pitch.
- **Rear-side mounting cut-out: 28.5 +0.2/0 × 21 +0.2/0 mm, corners max R3** ✓ (note 2 on the drawing). The front-mount cut-out is 28 × 20.
- Front body 27.5 × 19.5. It stands **5 mm** proud of the flange's rear face, which leaves ≈ 2.5 mm proud of the flange's front face ⚠️ (my reading of the "5" and "2.5" dimensions). Through a 1.70–1.85 mm coated lid, the inlet face sits **≈ 0.7 mm proud** of the outer surface ⚠️.
- E = **20.5 mm** (solder) behind the flange. Behind the lid's inside face that is 2.5 + 20.5 = **≈ 23 mm** ⚠️ (E taken from the flange rear face). The 1061 sits at 20.7 mm.
- Panel thickness up to 8 mm. **Mounting screw torque max 0.5 Nm** ✓.
- Ratings: IEC 10 A / 250 VAC; UL/CSA 15 A / 250 VAC. Dielectric > 2 kVAC L–N and L/N–PE. −25…70 °C. Housing UL94 V-0. Protection class I ✓.

### Qualtek 703W-00/06: numbers from drawing rev C
- Flange 40 ± 0.2 pitch, Ø3.4 holes (countersunk in the flange). Outer 50 × 22 mm ⚠️ (scaled from the R5 ends).
- **"Mounting inlet flange at back of cover": cut-out 30.3 +0.2/0 × 22.3 +0.2/0, R5** ✓. The body face is 30 × 22, so the gap is ≈ 0.15 mm per side.
- Body front 3 mm proud of the flange, so ≈ 1.2 mm proud of the lid ⚠️. Behind the lid's inside face: 17 − 3 + 5.5 eyelet ≈ **19.5 mm** ⚠️ (read from the section view).
- UL/CSA 15 A / 250 VAC; VDE 10 A / 250 VAC ✓.

### Lid and model changes (Schurter)
| Item | Now | With 3-144-633 |
|---|---|---|
| Cut-out (nominal; repo rule: cut nominal + 0.3 for coat) | 19.4 × 29.6 (cut 19.7 × 29.9) | **21.0 × 28.5 → cut 21.3 × 28.8**, long side along y as now, R ≤ 3 |
| Fastener holes | none | **2 × Ø3.5 at (146.7, −11) and (146.7, 29)** |
| Hole to its own cut-out edge | — | 20 − 14.4 − 1.75 = **3.85 mm web** (≥ 1 t = 1.6 ✓; SCS minimum ⚠️ not re-read) |
| Hole to outlet cut-out (outlet −y edge ≈ y 37.6) | — | 37.6 − 30.75 = **6.85 mm** ✓ |
| Flange zone inside the lid | — | x 135.2–158.2, y −15…33, z 335.2–337.7; nuts down to z ≈ 332 |
| Depth behind the inside face | 20.7 + axial joints → z ≈ 305 | ≈ 23 + axial joints → **z ≈ 303** (strap top 283.5 ✓; 1061's joint model reused) |
| Inlet position | (146.7, 9) | unchanged |

- **Model probe (my script, STL vertices and face centroids from `cad/out_tower17/stl/` at 21:14, not mesh-to-mesh ⚠️):**
  - Inside the flange-and-nut zone, only `panel_inlet_iec_c14` is present.
  - Nearest neighbours: the coax `w_h7_coax`, which at this x/y is at x 163–165, y ≈ −20, z ≈ 310; the PE leads `w_a3_pe_in` at x ≥ 158.6, z ≤ 319; and the outlet body from y 34.8.
  - The fastener nuts sit at chassis potential. They need no 6 mm mains rule, only interference checks.
  - Re-run `clearance_v17.py` and `assembly_v16.py` once it is modelled.
- **Hidden fasteners are not possible here.** PEM FH-M3 flush studs (as used for the lid bond) would sit 5.75 mm (centreline) from the inlet cut-out, below the repo's 6.35 mm hardware-to-cut-out rule. PEM's own FH-M3 edge minimum was not read ⚠️; if it is ≤ 5.75 mm, flush studs from SCS would hide the heads. Otherwise use **M3 × 8 ISO 7380 button heads from outside, with a washer and M3 nyloc inside on the flange** (torque ≤ 0.5 Nm).

### How it looks from outside
- **Rear mount:** the black inlet face (27.5 × 19.5) sits ≈ flush (≈ 0.7 mm proud ⚠️) in a 21 × 28.5 rectangular hole. The cut-out is cut 0.3 mm over nominal for coat, so a ≈ 0.75–0.9 mm dark shadow gap shows on each side ⚠️. Two Ø5.7 button heads sit 40 mm apart along y.
- **Today's snap-in:** a 30.5 × 23-class flange lip sits on top of the red lid with no visible screws.
- **Qualtek backup:** the gap closes to ≈ 0.15 mm per side (a cleaner shadow line), with the face 1.2 mm proud.
- Black stainless button heads match the black inlet. Coloured heads would have to be painted by hand, which is not recommended. Nothing is moulded or glued.

### What the vendor builds and what Chris does
- **Vendor (C15, one piece):**
  - Solder L/N/PE to the 3-144-633 eyelets and fit adhesive-lined boots over axial joints. Same leads and lengths as today, and the inlet PE lead still runs into the C17 splice.
  - Terminate the L-com C13 as before.
  - **Hipot L/N→PE on the finished cable and pull test the joints.** This restores the test that lid review 4 B1 said was lost.
  - Since nothing threads through a cut-out, C15 + C17 (and C16 up to its IDC tails) can ship as one lid harness.
- **Chris at lid assembly:**
  1. Snap the outlet in from outside, as now.
  2. From inside, offer the C15 inlet up into the cut-out. Fit 2 × M3 screws from outside with washers and nylocs inside, ≤ 0.5 Nm.
  3. Press the outlet IDC tails (C16, unchanged). That is still a Chris-made mains joint; see Note below.
  4. Plug the C13 into the charger.
  5. 500 V IR test and PE continuity, as already planned.
- **Docs to update** (main-battery and pcb): lid-parts.md §1 and the B1 section; README "Lid mains wiring order"; C15 rev P (the vendor fits the inlet, full hipot); C17 (inlet PE soldered by the vendor); BOM (6162.0005 → 3-144-633, + 2 × M3 × 8 button head, 2 × M3 nyloc, 2 × M3 washer); `tower17.py` CONNS (rectangle with screw holes: the `conn_holes` path with hole offset 20 from the centre along y, not along x as the current function does ⚠️ check axis); `flats` hardware-to-cut-out check.

### Safety
- UL-recognised C14 (E96454) at 15 A / 250 VAC against 4.5 A at 120 VAC. Rear-side mounting is the maker's listed mounting (drawing note 2), not a workaround.
- All live joints are vendor-made and hipot-tested. The mounting screws are accessible metal bonded to the lid, which is PE through the lid bond stud. No live parts are accessible.

---

## (c) Inline connector, vendor builds both halves: RANK 2
- **Idea:** keep the snap-in 6162.0005. The vendor builds (1) a short inlet pigtail, soldered, booted and hipot-tested, ending in a connector small enough to pass the 19.7 × 29.9 cut-out, and (2) the C13 lead ending in the mate. Chris threads the pigtail out through the cut-out from outside, snaps the inlet in, then mates one latching connector inside.
- **Candidate:** TE **Universal Mate-N-Lok 3-pos**, both halves free-hanging.
  - Plug housing 1-480700-0, $0.33, 86,807 in stock. Cap housing 1-480701-0, $0.37, 61,204 in stock.
  - Sockets 350550-1 (14–20 AWG), $0.18, 199,600 in stock. Pins: matching 350547-type ⚠️ not looked up.
  - Ratings are from memory and must be read from TE 108-1057 ⚠️: UL/CSA 600 V, ≈ 7–9 A per circuit with 18 AWG.
  - The live (inlet) side takes the **sockets**, so no live pin is exposed when unmated with the cord plugged in.
  - Alternative: Molex Mini-Fit Jr 5557/5559 (600 V UL ⚠️). Terminals 39-00-0039 / 39-00-0041 are in stock ($0.17). Housing part numbers not resolved on the DigiKey API.
- **Why not first:**
  - It adds a connector pair and six crimps to the mains path ("best part is no part"). The body (≈ 20 × 12 × 25 ⚠️) needs a place in the pack with ≥ 6 mm from LV and pack copper, plus a tie-down, and none is modelled. It also duplicates the disconnect the C13 already provides.
  - No first-make PE. That is acceptable for an internal connector mated with the cord unplugged ⚠️.
- **Anderson PP15/45:** rejected for mains. The housings are genderless, so L/N polarisation depends on how they're assembled, and there is no PE ordering. The PP45 is already used on the DC side, so a mix-up is possible.
- **JST VH** (MEAN WELL's usual AC-input connector): rejected. It has no free-hanging male, so it can't be used inline.

## (b) Rewireable C13 at the charger end: RANK 3
- **No new part is needed.** The model's C13 **is already field-wireable**: L-com ACPWRC-C13LR, screw terminals, 14–18 AWG (docs/power-train.md:243, D11). DigiKey lists it at $35.82 with stock not shown. The L-com drawing could not be fetched (403) ⚠️.
- **Flow:**
  - The vendor solders and boots the inlet, crimps **ferrules** on the open C13 end, and hipots the inlet end with the far ends separated.
  - Chris threads the three leads through the cut-out from outside, snaps the inlet in, and terminates L/N/PE in the C13. He tightens the terminals and fits the cord grip.
  - Chris then runs the 500 V IR test.
- **Better than soldering?** Only slightly.
  - Screw terminals with ferrules are designed for field wiring and need only a screwdriver. Solder joints at an eyelet need an iron in the lid and booting by hand.
  - But it is still three mains terminations by Chris, and the vendor hipot doesn't cover them.
  - The C13's cord grip is made for a round jacketed cord. Three loose UL1015 singles may not be gripped ⚠️ (drawing unread).
  - The vendor must **not** tin these ends: solder-tinned strands under a screw clamp cold-flow and loosen. Use ferrules.
  - It doesn't meet the brief's goal.

## Rejected other ideas
- **Enlarge the cut-out so the C13 passes (≥ 37 × 27) and bolt a SCS adapter plate carrying the snap-in inlet over it.** Adds a part, two seams and screws, and looks worse than (a).
- **Snap-in QC inlet (6162.0010) with vendor-crimped receptacles that Chris pushes on.** Already rejected in docs/reviews/inlet-leads-2026-12-03.md: no legal flag-lead exit (3.2 mm to the GV14 against 6).
- **Unfiltered C14 with factory flying leads.** None exist at DigiKey (inlet-leads doc, ≈ 300 parts checked).

## Note: the outlet is also a Chris-made mains joint
C16 has Chris press 14 AWG solid tails into the Qualtek 739W-X2/45 IDC slots at lid assembly (pcb cables README C16). If the aim is "every mains joint vendor-made", that joint remains after (a). The fix is the same pattern: a NEMA 5-15R with QC tabs, mounted from inside or snapped in first, with vendor-crimped receptacles that Chris only pushes on. The earlier /04 QC version lost on its 0.4 mm tabs' pull strength. Not researched here.

## Open items / ⚠️
- 6100-3: front protrusion and E datum (from the flange rear face), read off the drawing. Measure on receipt.
- PEM FH-M3 minimum C/L-to-edge (could hide the screw heads). SCS minimum hole-to-cut-out web for 5052 .063.
- Model probe was vertex-based; run the repo clearance and assembly checks after modelling.
- Mate-N-Lok and Mini-Fit Jr voltage ratings from memory (TE 108-1057, Molex PS-5556-001 not read).
- L-com ACPWRC-C13LR drawing (cord-grip range) not readable (403).
- Mouser not checked (blocks automated fetch).

## Sources
- Schurter 6100-3 datasheet, 01.10.2025: https://www.schurter.com/en/datasheet/typ_6100-3.pdf (read via headless browser; p. 3 dims, p. 4 order table: 3-144-633 = screw, solder 3.5 × 0.8, IP40, class I).
- Qualtek 703W-00/06 drawing rev C: https://www.qualtekusa.com/images/AC_Receptacles/pdfs/703w0006.pdf
- DigiKey: https://www.digikey.com/en/products/detail/schurter-inc/3-144-633/21665437 ($2.73, 70); https://www.digikey.com/en/products/detail/qualtek/703W-00-06/1164205 ($1.08, 3,027); TE 1-480700-0 ($0.33, 86,807), 1-480701-0 ($0.37, 61,204), 350550-1 ($0.18, 199,600); Molex 0039000039 / 0039000041 ($0.17).
- Repo: docs/lid-parts.md, docs/reviews/review-lid4-2026-12-03.md B1, cad/tower17.py CONNS (l. 326–336), cad/harness17.py:169, docs/power-train.md:243, docs/v16-decisions.md D11, lanes/pcb/cables/README.md C15–C17.
