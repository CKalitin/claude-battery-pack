# Lid panel parts: mains inlet, mains outlet, wake button

2026-12-03, main-battery helper. Closes the open lid part for NextPCB cable sheets **C07** (button → BMS J8), **C15** (A1 mains in), **C16** (A2 mains out), **C17** (A3 PE bonds).
Prices and stock are from the DigiKey ProductInformation V4 API, read 2026-12-03 (USD, qty 1). ⚠️ = not read from a maker document.

## Summary

**Superseded part numbers in this first table (final review, 16 Dec):** the inlet is now the **Schurter 6100-3** (screw-on, MB-23) and the outlet the **Qualtek 739W-X2/45** (IDC); see the review fixes below and docs/hardware-bom.md.

| Lid part | Chosen | Panel cutout | Depth behind panel | Terminals → harness mate | DigiKey 2026-12-03 |
|---|---|---|---|---|---|
| IEC C14 inlet | **Schurter 6162.0156** (series 6010, snap-in, V-Lock, 1.5 mm panel) | 27.5 (+0.2) × 20.0 (+0.2) mm, R ≤ 3 | E = 24.8 mm | L, N, PE: 6.3 × 0.8 → **TE 2-520184-2** (18–22 AWG, fully insulated) | $3.58, 138 in stock |
| NEMA 5-15R outlet | **Qualtek 739W-X2/04** (snap-in) | 24.5 (+0.2) × 24.5 (+0.2) mm | ≈ 30 mm ⚠️ (drawing dim, not labelled) | 4.8 mm FASTON tabs (or IDC for 18 AWG solid) → **TE 2-520194-2** (.187 × .032, 18–22 AWG, fully insulated) | $2.27, 43,545 in stock |
| Wake button | **E-Switch PV1F240SS** (Ø19, polished stainless, flat, SPST Off-(On), solder lugs) | Ø19.0 (+0.2) mm | 25.4 mm ⚠️ (drawing reading) | 2.8 mm tab / solder lug → **TE 7-520366-2** (.110, 22–26 AWG) ⚠️ tab thickness unconfirmed, or solder | $10.19, 964 in stock |
| PE bond (A3) | Both earth wires into **one M4 ring**, TE 165297 (16–14 AWG, #8/M4, non-insulated) | — | — | — | $0.55, 3,259 in stock |

**Misfits against `cad/tower17.py` CONNS (fix in the model):**
1. **Inlet:** cutout 27.5 × 20 is the modelled 20 × 27 ✓, but it is a snap-in: **delete the two clinch-nut holes** (`conn_holes`, ±17.5 mm). Depth 24.8 vs modelled 25.0 ✓ for the body; the mated 6.3 receptacles add ≈ 10–14 mm ⚠️ below the tab tips → ≈ 37–39 mm below the lid inside face, past z ≈ 308 (29.7 mm available). Needs either a wire bend allowance in the model or flag (90°) receptacles (open item).
2. **Outlet:** modelled 30 × 38 cutout is **too big**: the 739W-X2/04 cutout is 24.5 × 24.5, front flange 27 × 27. Change CONNS to (141, 42, 24.5, 24.5, 30, "n"-style no screw holes). Depth ≈ 30 mm + receptacles ≈ 40 mm ⚠️ → same overrun as the inlet.
3. **Button:** Ø19 ✓, depth 25.4 vs modelled 30 ✓ for the body; with receptacles ≈ 35 mm ⚠️ → overruns by ≈ 5 mm; soldering the leads instead (no receptacle) keeps it ≈ 30 mm.

## Requirements

| # | Requirement | Source |
|---|---|---|
| R1 | Lid is 5052, 1.6 mm, gloss red powder coat; lid is chassis / PE | task brief, docs/enclosure.md |
| R2 | Inlet IEC 60320 C14, ≥ 4.5 A @ 120 VAC (charger), with earth, UL/CSA recognised | brief; harnesses.md A1 |
| R3 | Outlet NEMA 5-15R, ≥ 3.3 A @ 120 VAC (inverter 400 W), UL listed | brief; harnesses.md A2 |
| R4 | Button momentary, low-level (3.3 V, ≈ 1 mA into BMS J8), IP-rated, stainless anti-vandal | brief |
| R5 | Fit modelled envelope: inlet 20 × 27 × 25 deep at (141, 0); outlet 30 × 38 × 30 deep at (141, 42); button Ø19 × 30 deep at (−120, −47); inside z ≤ 337.7, hang to z ≈ 308 | cad/tower17.py CONNS, LID_IN |
| R6 | Catalog parts, maker datasheets, buy links; never modify purchased parts | repo CLAUDE.md working rules |
| R7 | Quick-connect terminals so a vendor-built harness plugs on (no soldering on the lid preferred) | cable sheets C07/C15–C17; harness rule W1 |
| R8 | Inlet earth and outlet earth share one chassis tab (front +y top screw, y 77.8, z 312.35) | harnesses.md A3, D44 |

## 1. IEC C14 inlet

### Candidates

| Candidate | Mount | Panel s | Depth E (6.3 QC) | Rating UL/CSA | Price | Verdict |
|---|---|---|---|---|---|---|
| **Schurter 6162.0156** (6010-X-9990-A-415V) | snap-in front, V-Lock housing | 1.5 mm | **24.8 mm** | 15 A / 250 VAC | $3.58 | **Chosen**: fits the 25 mm envelope, no screws, earth is 6.3 × 0.8 |
| Schurter 6162.0024 (6010, standard housing) | snap-in front | 1.5 mm | 28.0 mm | 15 A / 250 VAC | $3.46 | Lost: 3 mm deeper than modelled |
| Schurter 6162.0025 (6010, 2 mm) | snap-in | 2.0 mm | 28.0 mm | 15 A / 250 VAC | $3.20 | Fallback if the coated lid is too thick for the 1.5 mm latch (see open items); 3 mm deeper |
| Schurter 6200.4315 (C14 + 1-pole 5 × 20 fuse) | snap-in | 1.5 mm | 25.5 mm | 10 A / 250 VAC | ⚠️ not priced | Lost: adds a fuse the charger already has (NPB-450 has an internal fuse ⚠️); cutout bigger (27.5 × 31.5 per DigiKey ⚠️); "best part is no part" |
| Schurter 6200.2300 (screw-on, 6.3 QC) | screw, panel ≤ 6 mm | any | 23.5 mm | 10 A / 250 VAC | ⚠️ not priced | Lost: fused, and hole pitch / screw size not readable from the datasheet text |
| Qualtek 701W / 703W, Schurter KE, Bulgin | — | — | — | — | — | **Not tried** (time) |

### Chosen: Schurter 6162.0156 (series 6010)
- Datasheet: Schurter type 6010, "IEC Appliance Inlet C14, Snap-in Mounting…", dated **01.10.2025** ✓ — https://www.schurter.com/pdf/english/typ_6010.pdf (HTML: https://at.schurter.com/en/datasheet/6010).
- Order table row: QC 6.3 × 0.8 on L/N and ground, black, s = 1.5 mm, V-Lock, config 6010-X-9990-A-415V → 6162.0156 ✓.
- Cutout 27.5 +0.2/0 × 20 +0.2/0 mm, corner max R3 ✓ (dimension drawing p. 2). V-Lock housing front 30.5 × 23 mm, front height 6 mm ✓.
- Depth E (V-Lock, 6.3 QC) **24.8 mm** ✓ (whether E is from the panel front or rear face ⚠️; taken as from the flange, so ≈ 23.2 mm behind a 1.6 mm panel).
- Ratings: IEC 10 A / 250 VAC; UL/CSA **15 A / 250 VAC** ✓; −25…70 °C; front IP20; PA6 UL94 V-0 ✓.
- Approvals: ENEC (VDE 40011871), cURus (UL E96454), CCC ✓; DigiKey also lists cCSAus.
- V-Lock: a plain C13 cord still fits; a V-Lock cord (Schurter VAC13KS family) latches ⚠️ (latching not needed).
- Harness mate: **TE 2-520184-2**, FASTON .250 × .032, 18–22 AWG, fully insulated nylon, red, 21.7 mm long, $0.34, 144,771 in stock (DigiKey A27817-ND) ✓ API. Three per inlet (L, N, PE).

### Buy links (2026-12-03)
- DigiKey 486-3789-ND, $3.58 (1), $3.04 (10), 138 in stock: https://www.digikey.com/en/products/detail/schurter-inc/6162-0156/2646983
- Mouser ⚠️ not checked (site timed out for automated fetch): https://www.mouser.com/c/?q=6162.0156
- Fallbacks at DigiKey: 6162.0024 $3.46 / 152 (https://www.digikey.com/en/products/detail/schurter-inc/6162-0024/2646935); 6162.0025 $3.20 / 98 (https://www.digikey.com/en/products/detail/schurter-inc/6162-0025/2646936).

## 2. NEMA 5-15R outlet

### Candidates

| Candidate | Termination | Cutout | Panel | Rating | Price / stock | Verdict |
|---|---|---|---|---|---|---|
| **Qualtek 739W-X2/04** | 4.8 mm FASTON tab **or** IDC (18 AWG solid) | 24.5 × 24.5 | 0.8–1.8 mm | 10 A / 125 VAC, UL/cUL/CSA | $2.27 / 43,545 | **Chosen**: only one of the three with tabs for stranded wire |
| Qualtek 739W-X2/40 | IDC only | 24.5 × 24.5 | 0.79–1.80 | 15 A / 125 VAC, cUL/UL ⚠️ (DigiKey) | $1.66 / 11,337 | Lost: IDC needs solid wire; harness is UL1015 stranded |
| Qualtek 739W-X2/45 (tamper-resistant) | IDC only | 24.5 × 24.5 | 0.79–2.00 | 15 A / 125 VAC ⚠️ | $1.79 / 8,140 | Lost: IDC; TR is nice-to-have but not required for a portable pack ⚠️ |
| Qualtek 739W-X2/03 | IDC | — | 0.79–1.80 ⚠️ | 15 A ⚠️ | not priced | Lost: IDC |
| Duplex / GFCI / Leviton / Interpower panel receptacles | — | — | — | — | — | **Not tried** (time); a GFCI is not needed: inverter output is floating ⚠️ (check NTS-400P output earthing) |

### Chosen: Qualtek 739W-X2/04
- Maker drawing: Qualtek 739W-X2/04 "AC receptacle", **rev C** ("Specifications Update"), drawn B. Zhang 01-22-02 ✓ — https://www.qualtekusa.com/images/AC_Receptacles/pdfs/739wx204.pdf
- Notes block ✓: rating **10 A 125 VAC**; approvals **UL, cUL, CSA**; panel thickness **0.8–1.8 mm**; copper wire only; IDC for "18 AWG" solid; "4.8 TAB FASTON terminal application (using solid or stranded wire)".
- Panel cutout **24.5 ± 0.2 × 24.5 ± 0.2** ✓; front flange 27 × 27 ✓.
- Depth behind panel: drawing dims 30, 24, 15.1, 8.5 are not labelled in the text extract; **≈ 30 mm overall ⚠️**.
- Tab thickness: 4.8 mm FASTON, 0.8 mm assumed (IEC 61210 4.8 × 0.8) ⚠️ — measure on receipt; the 0.5 mm-tab receptacle (2-520182-2) would be loose.
- Harness mate: **TE 2-520194-2**, FASTON .187 × .032, 18–22 AWG, fully insulated, $0.35, 60,705 in stock (DigiKey A27806-ND) ✓ API. Three per outlet (L, N, G).
- Load margin: 400 W / 120 V = 3.3 A vs 10 A rating ✓. Label the outlet "400 W max" (users will plug in > 10 A loads otherwise; the inverter limits it anyway).

### Buy links (2026-12-03)
- DigiKey Q338-ND, $2.27 (1), $1.93 (10), 43,545 in stock: https://www.digikey.com/en/products/detail/qualtek/739W-X2-04/1164209
- Mouser ⚠️ not checked: https://www.mouser.com/c/?q=739W-X2%2F04

## 3. Wake button

### Candidates

| Candidate | Ø | Terminals | IP | Contacts | Price / stock | Verdict |
|---|---|---|---|---|---|---|
| **E-Switch PV1F240SS** | 19 | solder lug / 2.8 mm QC (DigiKey) | IP65 | silver | $10.19 / 964 | **Chosen**: in stock, Ø19, tabs for a vendor harness |
| E-Switch PV1FW40SS | 19 | 300 mm 24 AWG UL1015 leads | IP65 | silver | $13.01 / 30 | Runner-up: no switch-end terminals at all; but leads are 24 AWG and the harness vendor would have to receive the switch |
| E-Switch PV1F240SSG (gold contacts) | 19 | solder | IP65 | **gold** | not stocked (API: no match) | Best for 1 mA logic but a factory-configured order ⚠️ |
| E-Switch PV7 | **22** | solder / leads | IP65 | ⚠️ | — | Lost: 22 mm, not 19 |
| APEM AV19 (stainless, tactile / IP67 option) | 19.2 | ⚠️ | IP65–67 | ⚠️ | — | Not settled: APEM PDF link returned the wrong file; no maker data read ⚠️ |
| E-Switch PVT4 (tactile, 50 mA 24 VDC), PV4 (IP67), SV4 | 19 | ⚠️ | 65–67 | ⚠️ | — | **Not tried** (time); PVT4 may suit low-level switching better ⚠️ |

### Chosen: E-Switch PV1F240SS
- Datasheet: E-Switch PV1 series, "Specifications subject to change without notice **8.27.2025**" ✓ — https://configured-product-images.s3.amazonaws.com/Datasheets/PV1.pdf (series page https://www.e-switch.com/product/pv1-series-long-life-anti-vandal-switch/).
- Part number decode ✓: PV1 / F flat / 2 solder / 4 Off-(On) momentary / 0 = 2 A 36 VDC / S polished stainless body / S polished stainless actuator / contacts none = silver.
- Panel cutout **Ø19.00 +0.20/−0.00 mm** ✓; panel thickness **1–8 mm** ✓; nut **M19 × 1.0**, 0.8 N·m ✓; front bezel Ø22 ✓.
- Depth: drawing shows 20.00 and 25.4 [1.0 in] ⚠️ (text extract, labels unreadable) → ≈ 25.4 mm behind panel incl. terminals ⚠️.
- Ratings ✓: 2 A 36 VDC, contact resistance 50 mΩ max, 1 M mech / 200 k electrical cycles, IP65, actuation 4 N, travel 2.5 mm, −40…85 °C. No UL listing stated (not needed at 3.3 V).
- ⚠️ **Low-level switching:** silver contacts, no minimum load stated. At 3.3 V / 1 mA silver can develop a film after long idle periods. Options: gold-contact build (PV1F240SSG, not stocked), or have the BMS J8 input draw a short wetting current. Flag for pcb (J8 design).
- Terminal: DigiKey lists "Solder, Quick Connect – 0.110″ (2.8 mm)" ⚠️ (not on the maker sheet; tab thickness unknown). Harness mate if 2.8 × 0.5: **TE 7-520366-2**, .110, 22–26 AWG, fully insulated, $0.44, 26,509 in stock (DigiKey A27793-ND) ⚠️ fit unverified. Safe alternative: solder the two 22 AWG leads to the lugs with heat-shrink (Chris hand-solders).
- BMS end: Molex 39-01-2020 + 39-00-0038 (already selected on C07).

### Buy links (2026-12-03)
- DigiKey PV1F240SS-ND, $10.19 (1), $8.80 (10), 964 in stock: https://www.digikey.com/en/products/detail/e-switch/PV1F240SS/3777992
- DigiKey wire-lead version 141-PV1FW40SS-ND, $13.01, 30 in stock: https://www.digikey.com/en/products/detail/e-switch/PV1FW40SS/26489279
- Mouser ⚠️ not checked: https://www.mouser.com/c/?q=PV1F240SS

## 4. Two mains earths on one chassis tab (C17 / A3)

- **Recommended (keeps A3 as drawn):** inlet PE wire (18 AWG green, TE 2-520184-2 on the 6.3 tab) and outlet G wire (18 AWG green, TE 2-520194-2 on the 4.8 tab) are both crimped into **one M4 ring, 16–14 AWG barrel**: 2 × 0.82 mm² = 1.64 mm² sits inside the 1.3–2.1 mm² barrel range ✓ (wire areas standard; barrel range per AWG).
  - Ring: **TE 165297**, ring #8 stud (fits M4 ⚠️ #8 = 4.2 mm hole), 16–14 AWG, non-insulated, $0.55, 3,259 in stock (DigiKey 165297-ND): https://www.digikey.com/en/products/result?keywords=165297 (TE catalog page not read ⚠️).
  - Under the front +y top screw with a star (external-tooth) washer onto bare metal; **mask the powder coat** at that screw and at the lid PE path ⚠️ (lid-to-body bond relies on bare contact).
- Alternative: two separate M4 rings stacked on the same screw (each 22–16 AWG). Simpler crimps, but a stacked ring pair loosens more easily; IEC 60950-style practice is one conductor per ring ⚠️.
- Not chosen: a two-tab earth stud (adds a part and a hole); a jumper from the outlet earth tab to the inlet earth tab (makes the outlet's earth depend on a FASTON on another part).
- Lid itself must also be bonded to PE (it is chassis): it is if the lid screws bite bare metal; otherwise add a lid-to-body jumper ⚠️ (check docs/harnesses.md).

## Traps found
1. **Tab thickness:** 4.8 mm FASTON comes in 0.5 and 0.8 mm; TE 2-520182-2 is for 0.5 mm. Mains tabs are 0.8 → 2-520194-2. Rule: match tab thickness, not only width.
2. **IDC-only receptacles** (739W-X2/40, /45) need 18 AWG solid wire; the harness is stranded UL1015.
3. **Snap-in parts and powder coat:** the snap latch range is for bare metal. 1.6 mm + 2 × 0.06–0.10 mm coat ≈ 1.7–1.8 mm ⚠️ vs the inlet's 1.5 mm latch and the outlet's 0.8–1.8 mm range. Mask the cutout edges (and size cutouts to the bare-metal number) or pick the 2.0 mm inlet.
4. **Mated depth ≠ body depth:** quick-connect receptacles add ≈ 10–14 mm ⚠️ below each tab.
5. PV7 is 22 mm, not 19 mm; "PV7F240SS-341" does not exist.

## Open items
- ⚠️ Model: delete inlet clinch-nut holes; outlet cutout to 24.5 × 24.5, no screw holes; add mated-receptacle + wire-bend volume (≈ 12 mm) under all three and check against what sits below (141, 0), (141, 42), (−120, −47).
- ⚠️ Measure coated lid thickness at the cutouts, or mask; choose 6162.0156 (1.5) vs 6162.0025 (2.0, but 28 mm deep).
- ⚠️ Button low-level contact reliability (silver at 1 mA) → pcb to confirm J8 wetting current or order gold.
- ⚠️ PV1 2.8 mm tab thickness and outlet depth to be measured on receipt.
- ⚠️ Mouser/second-source price and stock not checked (Mouser blocks automated fetch; no Mouser API key on the VM).
- Not tried: Bulgin/Qualtek/KE inlets, APEM AV19 (no readable maker sheet), E-Switch PVT4/PV4, duplex/TR outlets.

## Modelled 2026-12-03 (after the overnight audit)
- **Inlet changed to Schurter 6162.0025** (2.0 mm panel version, $3.20, 98 in stock): the coated 1.6 mm lid is 1.7–1.85 mm (SCS powder coat .002–.005 in per side), past the 1.5 mm latch of 6162.0156. ⚠️ 2.0 mm latch range for a 1.7–1.85 panel not read from Schurter's sheet. 3 mm deeper (28 mm); modelled depth with FASTONs 38 mm.
- **Outlet 739W-X2/04:** cutout 24.5 × 24.5 (+0.1 cut); panel range 0.8–1.8 mm ⚠️ coated lid sits at the top of it; depth with FASTONs 40 mm.
- **Button:** leads soldered, no receptacles: 30 mm.
- No panel screws and no lid clinch nuts any more (all three snap in).
- **Lid PE bond (audit F4):** PEM FH-M3-10 flush stud pressed by SCS before coating at (118, 0), internal-tooth washer, ring, M3 nyloc inside; green/yellow jumper to the PE lug (third tail on the A3 PE barrel). ⚠️ SCS flush-stud hole and spec unread (3.0 mm assumed). Body halves bond through the chased tab threads to the bare plates; bench bond test on all three.

## Independent lid review (2026-12-03, docs/reviews/review-lid-2026-12-03.md): fixes
- **B1:** the outlet body (live FASTONs) was 1.76 mm from the bare 5191 output-stud tip; the clearance check never included the lid connectors. Outlet moved to x 147.5 (≥ 6 mm from the stud tip and the strap-top nut); `panel_inlet` / `panel_outlet` are now in the mains clearance set.
- **M1:** makers' cutouts are +0.2 / −0; cut nominal + 0.3 so 0.10–0.25 mm of coat still leaves ≥ nominal.
- **M2: inlet now Schurter 1061, 6162.0010** (panel 1.6–2.0 mm, cutout 29.6 × 19.4 +0.2, E 28.9 mm, $3.11, 2,136 in stock at DigiKey). The 6010 latches are a fixed thickness and would rattle on a 1.70–1.85 mm lid. ⚠️ outlet's 1.8 mm max can be exceeded: scrape the inside-face coat around the outlet cutout, measure.
- **M3:** L and N tabs are side by side; the inlet is turned so both flag receptacles exit +y. pcb: flag receptacle per C15 (the reviewer names TE 2299280-1 POD-LOK as an alternative).
- **M4:** lid PE bond: one description: SCS PEM FH-M3-10 flush stud at (124, 22) in the lid (OK in 5052 .063, 8.95 mm to the nearest edge), star washer, ring, M3 nyloc; green/yellow lead `w_a3_pe_lid` from the PE splice barrel beside the PE lug, modelled. The (118, 0) location above is superseded.
- **M5: button:** gold-contact code is **PV1F240SSG** (E-Switch configurator) but no distributor stock found. Open: pcb adds wetting (capacitor discharge) on J208, or order SSG from E-Switch. Until settled, PV1F240SS stays in the BOM ⚠️ dry-circuit risk.

## Second lid review (2026-12-03, docs/reviews/review-lid2-2026-12-03.md): fixes
- **B1′ (inlet leads):** the inlet's tab row now runs along y. Flags exit outward: **N +y** straight into the A1 bundle; **L −y** on its own 18 AWG lead (`w_a1_ac_L`) round the inlet's +x side, clear of the B+ sense lead. The coax was moved 12 mm further −y, clear of the L flag. The flag zone in the model is now ±5 mm in x and 3.5 mm past each end of the tab row in y.
- **M1′:** the lid stud moves to **(166, 60)**, 8.3 mm from the outlet cut-out and 8.65 mm from the bend. The flats check now tests hardware-to-cut-out distance (≥ 6.35 mm).
- **M2′ (one PE topology):** one closed-end splice (4 × 18 AWG: charger PE, inlet PE tab lead, outlet ground, lid bond) sits in the pack at the front plate's +y top corner, beside the PE lug. A single lead runs from it to the PE ring (TE 165297) under the lug nut. The lid bond goes from that splice to the stud at (166, 60). This supersedes the (118, 0) and (124, 22) positions above, and any text that has the lid bonded through its screws.
- **M3′:** the outlet's 3 solid IDC tails and their splices are modelled as a block on the outlet's −y face (15 × 3 × 8 mm). A2 inside the pack is 48.9 mm plus the 150 mm loop (to the outlet terminal, until 16 Dec; since 17 Dec it ends in the C16 WAGO pair: 65 mm modelled loop, cut 270 per pcb rev W).
  - **Updated 2026-12-16 (pcb harness sheets rev V, 4f361894):** the L and N tails join A2 in **2 × WAGO 221-412** lever connectors (C16), not splices. The sheet carries the fit notes: keep out of y < 42 (5191 fuse lift-out x 113–133 and the strap-top nut), levers closed before the lid shuts, each tied to the A2 bundle on the lead side. **Solid check, 16 Dec 2026 (full v17 build):** the 10 Dec placement (pair standing, side by side along x, centre (131, 56, 304.5)) **fails: the +x WAGO overlaps the NEMA outlet body by 929 mm³**; its mains gaps (≥ 12.3 mm to LV and pack copper) were fine. **Moved to centre (118, 60, 312)** (pair standing, side by side along x: x 104.6–131.4, y 55.9–64.2, z 302.7–321.3), the first clash-free placement of the 8 mm sweep (cad/checks/c16_wago_fit.py) with no LV wiring or pack copper within 8 mm, tail reach 38 of 60 mm; full check run 16 Dec PASS: no interference, nearest LV 10.9 mm (BMS board; the NTC probe at 8.5 mm was dropped 16 Dec), assembly and fuse lift-out PASS (`tower17.WAGO_C`). A2 ends in them since 17 Dec: a dressed loop (R 6, 65 mm) out of CN500 under the pair and up into its bottom entry face (the router alone shortened it to a 30 mm kink); full run 17 Dec PASS: interference none, clearance PASS (mains to LV 6.2 mm minimum, unchanged), assembly PASS, footprint PASS. ⚠️ Not yet in the CAD: the 10 Dec fit was a 1 mm voxel map of the 4 Dec STLs; the solid placement sweep (`cad/checks/c16_wago_fit.py`) runs after the 16 Dec Blender renders, then the WAGOs are modelled and the clearance and assembly checks re-run.
- **Lid review 3 minors (2026-12-03):** the outlet is the **739W-X2/45** (panel 0.8–2.0 mm): no coat scraping needed, and older /04 notes above are superseded. The lid bond lead carries the same 150 mm service loop as the other lid leads (pcb C17: 230 mm), so it is never the first lead to take strain when the lid sits beside the pack. The clearance check's low-voltage set now includes the LED board, antenna, button, relay and GV14.
- **PE ring (pcb, 2026-12-03):** TE 165297 takes 16–14 AWG only (TE CD 165297 rev D2); the single 18 AWG splice-to-lug lead uses **TE 2-34108-2** (22–16 AWG, #8/M4, non-insulated, $0.19) ⚠️ drawing not yet read. Same M4 stud and lug: no CAD change. References to 165297 above are superseded.

## Lid review 3 (2026-12-03, docs/reviews/review-lid3-2026-12-03.md): fixes
- **B1:** the L flag touched the GV14 housing (0.06 mm) once the wider low-voltage set was applied. Inlet moved to **(143, 6)** (its −y flag end ≥ 6 mm from the GV14 top, its body clear of the 5191 fuse lift-out); outlet to **(147.5, 44)**; the L lead crosses the GV14 at z ≥ 316.
- **M1:** inlet PE tab is mid-row (L, PE, N), offset ≈ 4.5 mm in x ⚠️ scaled; its flag exits **−y** beside L's. The flag zone covers all three receptacles.
- **M2:** README and these notes now carry one topology and the final positions.
- **Clearance rule scope (2026-12-03):** the 6 mm mains-to-LV / pack-copper rule now applies to the live conductors and the live connector bodies (A1 L/N, A2, inlet, outlet, C13, CN500). The PE leads (w_a3_*, w_a1_pe) are at chassis potential and are checked for interference only, like other insulated wiring. ⚠️ for the next reviewer to confirm.
- Inlet now at **(146.7, 9)**: its body clears the 5191 fuse lift-out by x, and the L lead can arc up from the −y flag with ≥ 6 mm over the GV14 top. Outlet at **(147.5, 45)**.

## Inlet with soldered leads (2026-12-03, docs/reviews/inlet-leads-2026-12-03.md)
- With push-on receptacles the live lead had no legal exit at the inlet: flags run along the tab row into the GV14 (3.2 mm against 6), straight ones drop toward the pack + strap, and nothing can pass over the inlet body, which reaches the lid.
- No unfiltered C14 with factory flying leads exists (≈ 300 DigiKey C14 parts; only EMI filters, too deep).
- **Chosen: Schurter 1061 6162.0005**, the solder-terminal twin of 6162.0010: same body, latch (1.6–2.0 mm) and cut-out 29.6 × 19.4, ≈ 20.7 mm behind the panel, $3.07, 96 in stock (DigiKey 486-4413-ND). Backup 6162.0007 (long solder terminals). UL/CSA 15 A / 250 VAC.
- 18 AWG UL1015 leads hooked through the eyelets and soldered so all three leave **+y**, adhesive-lined heat-shrink, tied within 30 mm. Chris can hand-solder; or the harness vendor solders the inlet (W1). Modelled depth 24 mm; the joints are a block on the inlet's +y face.
- The outlet moves to **(147.5, 50)** to leave a corridor for the A1 bundle; its IDC tails and splices sit on its −y face. Lid stud **(167.5, 60)**.

## Lid review 4 (2026-12-03, docs/reviews/review-lid4-2026-12-03.md): fixes
- **B1:** the vendor cannot ship the inlet soldered on, because the molded C13 at the other end of A1 won't pass the cut-out. C15 comes stripped and tinned at the inlet end; Chris snaps the inlet in, then solders and boots the leads (README, "Lid mains wiring order"). pcb updates C15.
- **M1:** joints modelled as axial sleeved joints plus their bend, reaching z ≈ 305 below the lid (strap top 283.5, coax well clear).
- **M2:** the A1 bundle now runs to the joints, not just to the body's +y face.

## Decision (Chris, MB-23, 2026-12-03: "Decision: A. The part is 3 dollars? Yea option a")
- Inlet: **Schurter 6100-3, 3-144-633**, rear (inside) mounted, solder terminals, UL/CSA 15 A / 250 VAC, $2.73 (DigiKey, 70 in stock). Cut-out 28.5 × 21 (+0.3), 2 × Ø4.0 holes at 40 mm pitch along y, Schurter M3 × 10 button + spring washer + nut, 0.4 N·m.
- The harness vendor builds and hipots the whole C15 + C17 lid harness. The 6162.0005 snap-in and the "Chris solders" steps are superseded.
- Review: docs/reviews/review-rearinlet-2026-12-03.md. Open minor: no drip seal round the inlet face (a silicone bead if used outdoors).

## PE bonding of the whole shell (2026-12-04)
- The lid stud stays at **(167.5, 60)**; its hole is now drawn at SCS's H for FH-M3-10, **.121″ (3.07 mm)**, read from SCS's hardware catalog popup on 2026-12-04 (was 3.0 ⚠️ from memory). K = N = .250″ (6.35) ✓ as the flats check used.
- The PE splice is now the PE ring's barrel on the **front-plate PE stud (FH-M4-12 at y 75, z 324)**, no longer under the +y top screw. Plates have their own studs, the body halves clinch nuts, linked by jumpers: docs/enclosure.md, "Protective earth through powder coat: bonded design".

- **C16 L/N splices → WAGO 221-412 (pcb proposal, 2026-12-10; sheet change at pcb's next rev):** the Molex 19164-0043 isn't stated to take solid wire; the C16 tails are 14 AWG solid. WAGO 221-412: 13.1 × 8.3 × 18.6 mm, 24–12 AWG solid, stranded or fine-stranded, UL 600 V / 20 A, UL 486C (WAGO data sheet 10.12.2026, per pcb ⚠️ not read by main-battery). Fit check (1 mm voxel map from the v17 STLs of 4 Dec, x 100–175.5, y ±84.5, z 284–337.7): both fit with 1 mm margin side by side in 28 × 10 × 21 mm centred at (131, 56, 304.5), or end to end in 10 × 15 × 40 mm at (131, 49.5, 304), 17–20 mm from the outlet base centre, inside the 60 mm tails. Keep them out of the 5191 fuse lift-out (y < 42 over x 113–133) and the strap-top nut; levers closed before the lid shuts. Main-battery said OK to pcb.
- **MB-47 (19 Dec): outlet with solder lugs, PE splice on the lid.** Chris: "Why do you need Wagos or butt splices in the first place? Delete the fucking part". The outlet is now the **Qualtek 738W-X2/35** (snap-in, tamper-resistant, tin-plated brass solder lugs t 0.6, panel 0.8–2.0 mm, cut-out 24.5 × 24.5 +0.2, 15 A 125 VAC, UL / cUL; drawing p. 1, drawn R. Nuti 11-03-16; DigiKey USD 1.54, 9,743 in stock, 2026-12-19). C16 L, N and FG are soldered straight onto its lugs (L and N under Qualtek Q2-F3X-1/4 heat-shrink); the two WAGO 221-412, the 14 AWG tails and the JN418 are gone. Lost: the 739W-X2/04 with FASTONs (panel 0.8–1.8 against the coated lid's 1.70–1.97, and 0.4 mm tabs where TE's receptacles want 0.51), the 739W-X2/45 IDC (14 AWG solid only, so it needs a splice), Interpower 88212100 / 88261100, Eaton 49-2W-BU, Power Dynamics PD-515R-6, Abbatron 1280-103 (v16-decisions.md D60). Margin: the coated lid is 0.03 mm under the 738W's 2.0 maximum at the worst case; README step 17a presses the bare outlet in first. The lid stud is a **PEM FH-M4-12** (7.49 mm to the edge, 7.75 to the outlet cut-out, 7.43 to the bend area; SCS K = N 7.19) carrying the TE 35605 PE splice ring.
