# Independent review: lid-parts batch (v17-audit-final..v17-lid-clean, 9796f6e)

Reviewer: fresh helper of main-battery, 2026-12-03. I did not write this batch. No CAD build was run. I read the diff, `docs/lid-parts.md`, the run log, `lid.dxf` (ezdxf) and the existing STLs (vtk distance queries only).
Sources were downloaded on 2026-12-03:
- Schurter `typ_6010.pdf` and `typ_1061.pdf` (schurter.com/en/datasheet/…)
- Qualtek `739wx204.pdf` rev C
- E-Switch `PV1.pdf` (8.27.2025)
- PEM catalog page for FHS-M3-8
- SCS `/guidelines/hardware/` and `/guidelines/hardware/catalog/`
- DigiKey ProductInformation V4 API

## Verdict
The batch is not ready to order. I found 1 blocker-class gap and 5 majors; all can be fixed in the model or the docs. The DXF geometry itself is clean. The flush stud is right and available from SCS in 5052 .063.

## BLOCKER
**B1. The live parts of the outlet are 1.8 mm from the bare pack + M10 stud, and no check sees it.**
- `clearance_v17.py` puts only `w_a*`, `plug_c13` and `plug_cn500` in `MAINS`. `panel_inlet_iec_c14` and `panel_outlet_nema515` are in neither MAINS nor LID_TOP-checked pairs. These two bodies contain the live FASTON receptacles: the model says "body incl. FASTONs".
- Measured with vtk on the current STLs:
  - `panel_outlet_nema515` to `bs5191_stud_0` (pack +, tip at x 127, y 32.4, z 297.5): **1.76 mm**.
  - `panel_outlet_nema515` to `nut_strap_top`: **5.35 mm**.
  - Both are under the 6 mm mains rule. The run log still says CLEAN because these pairs are never tested.
  - The inlet is fine: 17.1 mm to `nut_strap_top` and 17.4 mm to the 5191 stud.
- The modelled box is a crude 24.5 × 24.5 × 40 block. The real outlet is 24 × 24, about 27 mm deep, plus receptacles under the tabs. So the real gap may be larger, but that isn't shown either way.
- **Fix:**
  - Add `panel_inlet`, `panel_outlet` (and the flag receptacles once modelled) to `MAINS` in `clearance_v17.py`.
  - Then either model the outlet as body + tab/receptacle zones from the Qualtek drawing, or move the outlet away from the 5191 stud (+x / +y) until it reads ≥ 6 mm.
  - Rerun the clearance check.

## MAJOR
**M1. The snap-in cutouts close below the makers' minimum after powder coat.**
- Both makers give the cutout as **+0.2 / −0**:
  - Schurter 6010 (p. 3): 27.5 +0.2/0 × 20 +0.2/0, corners max R3.
  - Qualtek 739W-X2/04 drawing: **24.5 +0.2/−0**. lid-parts.md wrongly says "±0.2".
- The DXF cuts are nominal + 0.2:
  - inlet 20.2 × 27.7 (measured);
  - outlet 24.7 × 24.7 (measured).
- SCS powder adds .002–.005 in per side, so the opening shrinks by 0.10–0.25 mm. The coated opening is then:
  - inlet 19.95–20.10;
  - outlet 24.45–24.60.
  - Both lower ends are under the maker's minimum.
- **Fix:** cut at nominal **+0.3** (`g = 0.15` per side). The coated opening is then nominal +0.05…+0.20, inside the window. SCS cut tolerance (≈ ±0.13 mm ⚠️ not re-read) still applies, so fit-check on a coated coupon if one is available.

**M2. The coated lid may be too thick for the outlet latch, and the 6010 inlet is a fixed-thickness latch.**
- **Qualtek 739W-X2/04:** panel 0.8–1.8 mm (drawing notes ✓; DigiKey 0.79–1.80 ✓).
  - The coated lid is 1.70–1.85 mm before sheet tolerance (5052 .063 ≈ ±0.1 mm ⚠️). It can exceed 1.8, and then the latch won't seat.
- **Schurter 6010 / 6162.0025:** the datasheet offers discrete s = 0.8/1.0/1.2/1.5/2.0… with no range given (p. 1, p. 5).
  - Schurter's 6102-5 page gives **±0.05 mm** tolerance on snap-in panel thickness. Assuming the same for 6010 (⚠️ not stated in typ_6010), a 2.0 mm latch on a 1.70–1.85 lid leaves 0.15–0.30 mm axial play. It is retained but rattles.
  - The earlier 6162.0156 (s = 1.5) would not have latched even on bare 1.6 mm sheet.
- **Fix (inlet), recommended:** switch to the **Schurter 1061**, a ranged snap-in, order no. **6162.0010** (DigiKey lists it as "6162.001").
  - Class I; QC 6.3 × 0.8 on L/N/PE; panel range **1.6–2.0 mm** (typ_1061 p. 1, p. 3).
  - Cutout **29.6 +0.2 × 19.4 +0.2**; E (6.3 QC) **28.9 mm**.
  - UL/CSA 15 A 250 VAC.
  - DigiKey 2026-12-03: **$3.11, 2,136 in stock**, https://www.digikey.com/en/products/detail/schurter-inc/6162-001/2646922
  - The latch range covers the coated lid with margin. The cutout grows 2.1 mm in y. At (141, 0):
    - web to the outlet ≈ 14.8 mm;
    - flush stud at (124, 22) still ≥ 6.35 mm from the cut edge (≈ 7.2 mm in x).
  - Re-check the 1061 tab layout for the flag receptacles (M3).
- **Fix (outlet):** scrape or sand the powder off the **inside** face in a ~3 mm band around the outlet cutout, where it can't be seen. That brings the latch stack to ≈ 1.65–1.73 mm. Measure the delivered lid with calipers at the cutouts before fitting. An alternative outlet with a wider panel range was not searched (739W-X2/45 goes to 2.0 mm but is IDC-only).

**M3. Flag receptacles: the L and N leads can't both leave +y, and the cable sheet still says straight receptacles.**
- **Tab layout:** the 6010 drawing (p. 3) shows the three 6.3 mm tabs in a row along the 27.3 mm long axis, which is +y in the model. The blades lie in the y–z plane. L and N are coplanar ≈ 14 mm apart ⚠️ (scaled from the drawing). PE is in the middle, offset in x.
- **Why +y fails for N:** a 90° flag receptacle's barrel leaves in the plane of its blade, along the blade width, so along ±y here. The N flag pointed +y runs straight into the L receptacle.
- **Fix:**
  - Use a right-hand flag on L and a left-hand flag on N: L exits +y, N exits −y.
  - Or N straight with heat-shrink, if the strap clearance allows.
  - Then remodel the N lead route around the inlet. The −y side sits toward the 5191 fuse lift-out prism, so re-check it.
  - PE (offset in x) can exit either way.
- **Real part, 18 AWG, 6.3 × 0.8:** **TE 2299280-1**, POD-LOK 250 flag receptacle, 22–18 AWG, tab 0.79 mm, 90° flag, brass/tin, mating end insulated.
  - DigiKey 2026-12-03: **$0.38, 6,715 in stock**, https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2299280-1/9565520
  - Only the mating end is insulated, so the crimp barrel needs heat-shrink. Flag dimensions are ⚠️ (TE QRG blocked to automated fetch).
  - TE also lists LH/RH flag variants (e.g. 2384863-3, "FASTON 250 STD REC LHFLG 22-18", no stock shown).
- **Docs out of step:**
  - `lanes/pcb/cables/README.md` C15 and `bom.csv` row 23 still specify the straight **TE 2-520184-2** for L/N.
  - Per the code comment, straight receptacles put the leads 4.8 mm from the strap.
  - Tell pcb to change C15 (and the PE tab if it is also flagged).

**M4. The lid PE bond path is described three different ways, and its wire isn't modelled.**
- **lid-parts.md:** stud at **(118, 0)**, jumper as a "third tail on the A3 PE barrel".
- **tower17.py:** `LID_BOND = (124, 22)`. The DXF hole is at (124, s 140.87), which is y = 22 ✓.
- **Cable README C17:** a closed-end PE splice by the inlet (C15 PE + inlet-tab pigtail + chassis wire + lid bond), plus an M3 ring. Its lengths say "route not modelled".
- **harness17.py** has only `w_a3_pe_in` and `w_a3_pe_out`. There is no lid-bond wire and no splice, so assembly and clearance never test the PE path for the lid.
- **Fix:**
  - Pick one topology.
  - Model the lid-bond lead (stud to splice/lug) with the 150 mm service loop.
  - Correct the doc coordinates.
- **Electrical path, verified OK:** SCS installs hardware before powder coat and caps or plugs it ("Hardware is installed before powder coating, hardware will be capped/plugged before coating", SCS hardware guidelines). So the stud-to-sheet clinch and the threads are bare, and the path is lid → clinched stud → threads → nyloc → ring.
- The internal-tooth washer between ring and coated face adds nothing electrically. Put the ring directly under the nut, or the washer between ring and nut.
- Bench test: lid stud to PE pin of the inlet ≤ 0.1 Ω at ≥ 10 A, per the usual earth-continuity practice ⚠️ (standard not cited).

**M5. Wake button: there is no stocked gold-contact flat polished PV1.**
- **Ordering code**, from E-Switch PV1 datasheet p. 1, configurator (8.27.2025): **PV1F240SSG** = PV1 / F flat / 2 solder / 4 Off-(On) / 0 2 A 36 VDC / S polished stainless body / S polished stainless actuator / **G gold contacts**. ✓
- **Stock, 2026-12-03:**
  - DigiKey: productdetails returns **404 for PV1F240SSG**, so it isn't carried.
  - Mouser: could not verify (automated fetch blocked).
  - Web search found no distributor listing.
- **Nearest gold-contact variants listed at DigiKey, both 0 stock (non-stock):**
  - **PV1F240BBG** (brushed stainless, flat): $8.18 unit, https://www.digikey.com/en/products/detail/e-switch/PV1F240BBG/4028674
  - **PV1H240SSG** (high actuator, polished): $7.75. Heilind lists it too.
- PV1F640GG is a gold-*finish* actuator with screw terminals, not gold contacts. Don't confuse them.
- The PV1 drawing note confirms the stock part's contacts: "contact material: silver plated copper".
- **Recommendation:** keep the stocked PV1F240SS ($10.19, 964 at DigiKey) and have pcb give J8 a wetting current. One way: about 1 µF across the switch, discharged through the contacts on each press (a short pulse of tens of mA cleans silver film), plus a ≥ 1 mA pull-up while pressed. The other way is a factory order of PV1F240SSG direct from E-Switch (lead time and MOQ unknown ⚠️).
- Also note: DigiKey and the PV1 wire-lead drawing say −20…55 °C, while the datasheet spec table says −40…85 °C ⚠️.

## MINOR
- **m1** `bom_v17` lid row still says "4 clinch nuts" and "v16.3 live quote + clinch nuts". The lid now has no clinch nuts, but has 1 FH-M3-10 plus a capped stud through powder coat. Hardware insertion isn't priced (≈ $1–3 ⚠️). Re-quote the lid live.
- **m2** `fasteners17.py` PARTS["lid"] still lists "clinch nut M3", and the DXF has no 4.27 hole. Harmless but stale.
- **m3** SCS resizes hardware holes automatically. FH-M3-10 is **H = .121 in (3.07 mm)**, not 3.0. The 3.0 in the DXF is fine (SCS resizes); update the ⚠️ comment.
- **m4** SCS says flush studs "may sit raised .015 in". The head will stand ≈ 0.4 mm proud and coated on the cosmetic top face. Note it for Chris, or flip it to an inside-only stud. FH heads must be on the top face, so state the insertion side in the SCS order.
- **m5** Outlet footprint exemption: `panel_outlet_nema515` +0.25 mm past the cell footprint (exempt as lid). OK, but it disappears if the model gets the real 24 × 24 body.
- **m6** Step 16 says "150 mm loops". Nothing checks that three mains leads, a PE jumper and the button lead fold into the 30–40 mm under-lid space when closed (the sweep only lowers the lid). Model the folded loops, or state where they lie.
- **m7** Qualtek parts list: contacts are "bronze strip t = 0.4 mm". The tab thickness is still unknown (0.4 single vs 0.8 folded). TE 2-520194-2 is for 0.8 (.032) tabs. On a 0.4 tab it would be loose, and a loose mains FASTON runs hot. Measure on receipt, or ask Qualtek, before the harness vendor crimps. The ⚠️ is already in C16; raising it to "blocks C16 release".
- **m8** Inlet depth: E = 28.0 mm (6.3 QC, standard housing) is measured from the flange rear face, which is the panel front. That gives ≈ 26.3 mm below the inside face; the modelled 34 leaves ≈ 7.7 mm for the flag receptacle. Plausible ⚠️ (flag dimensions unread). With the 1061, E = 28.9 mm.

## Verified OK
- **Lid DXF** (ezdxf):
  - 4 polylines + 8 circles + 6 bend lines.
  - Inlet slot centred on s 118.87 = y 0 ✓; outlet on y 42 ✓; flush-stud hole Ø3.0 at (124, s 140.87) = model (124, 22) ✓.
  - Six Ø4.5 lid-skirt holes and the Ø19.4 button ✓.
  - No leftover panel-screw or clinch-nut holes ✓.
- **SCS FH-M3-10** (catalog read 2026-12-03):
  - carbon steel, zinc;
  - 5052/6061/7075 **0.040–0.250 in**, so **.063 ✓**;
  - K/N (C/L to cut edge or bend) **.250 in = 6.35 mm**; length .393 in.
  - The stud's nearest cut edge is the outlet corner at **8.95 mm** ✓, the inlet corner at 10.7 mm ✓ (with the 1061 cutout ≈ 7.2 mm ✓), and the nearest bend line 46.6 mm ✓.
  - PEM FHS-M3-8: hole 3.0 +0.08, min sheet 1.0 mm, C/L to edge 5.6 mm ✓, consistent.
- The SCS powder-coat build-up of .002–.005 in per side, used in the code comment, is correct.
- **Inlet:** 6010 UL/CSA 15 A 250 VAC, cURus E96454, QC 6.3 × 0.8 on L/N/PE for 6162.0025 ✓. DigiKey 6162.0025: $3.20, 98 in stock, panel 2.00 mm ✓.
- **Outlet:** 739W-X2/04 rev C, 10 A 125 VAC, UL/cUL/CSA, flange 27 × 27, 30 mm overall ✓. DigiKey $2.27, 43,545 ✓.
- The modelled inlet flange (26 × 33.5 × 3) envelopes the real 24 × 31.2 × 3 ✓.
- The coax at the inlet is 5.3 mm away and is LV-to-mains insulated wire; the earlier −40 reading was a sign artefact ✓.
- Mains wire to pack copper is 6.3 mm min (clearance.txt), PASS as reported, but see B1 for the bodies.
- **Assembly order for the snap-ins with powder coat on:** fit each snap-in from the outside with the lid off and upside down, then push the receptacles on from inside. That works, because flagged receptacles won't pass through the cutout pre-attached, so they must go on after the part is snapped in. The button can go in with its leads soldered: the Mini-Fit plug passes through the M19 nut ✓. Removing a snap-in later needs the latches squeezed from inside ⚠️.

## Not verified
- Real flag receptacle dimensions (TE QRG 403 to automated fetch).
- 1061 tab positions.
- SCS laser cut tolerance.
- 5052 .063 thickness tolerance.
- Mouser stock for any part.
- Whether E-Switch takes small orders of PV1F240SSG.
- Qualtek tab thickness.
- Earth-continuity test standard and value.
