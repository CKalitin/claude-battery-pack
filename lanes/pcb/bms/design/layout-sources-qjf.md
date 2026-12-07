# Maker layout / installation sources, BMS parts (PCB-25, group QJF)

Data gathering only, no judgement on the board. Files are in `lanes/pcb/bms/design/datasheets/`. Dated 2026-12-07.
Quotes ≤ 30 words. "(drawing)" = numbers read off the maker's drawing image (the PDF text layer is outlines). ⚠️ = ambiguous, reviewer should re-read the page.

## Q801/Q802 Infineon BSZ146N10LS5ATMA1 (PG-TSDSON-8 FL)
- Docs: `BSZ146N10LS5ATMA1.pdf` = Final Data Sheet Rev. 2.3 (2021-03-17), 11 pp. `BSZ146N10LS5_footprint_PG-TSDSON-8-26.pdf` = Infineon footprint drawing, 1 p. (no revision stamp; file title says PG-TSDSON-8-26, the data sheet package is PG-TSDSON-8-U03 rev 03, 20.10.2020, "Outline PG-TSDSON-8 FL"; ⚠️ confirm the footprint drawing is for this package variant).
- Footprint (footprint pdf p.1, drawing): "copper / solder mask / stencil apertures", "All dimensions are in units mm", "All undimensioned radii is 0.075mm".
  - Copper: drain pad 2×1.145 = 2.29 wide, 1.9 tall incl. 0.46 below the centre line; 4 drain fingers 0.34 wide on 0.65 pitch (6× 0.65 spacings), finger length 0.65; source/gate row: pad 0.9 tall, fingers 0.34 wide, 0.45 deep slots, 0.65 pitch; separate gate pad right side 0.9 tall.
  - Stencil: apertures 0.24 wide ×0.6 (4× fingers), 0.24×1.4 (2×), centre pad 1.09×1.4, small apertures 0.35×0.65, 0.668 ×0.35 (2×); positions 0.975, 1.55, 1.225, 1.5, 1.7, 0.7, 0.76, 0.11 as drawn. ⚠️ the stencil figures are hard to attribute to pads from text, re-read the image.
- Package (DS p.10, Fig. 1, PG-TSDSON-8-U03): "Package - Group Number PG-TSDSON-8-U03, Revision 03, Date 20.10.2020". A 0.90–1.10; D/E 3.20–3.40; D1 2.19–2.39; E1 2.01–2.21; D2 1.54–1.74; E2 0.10–0.30; b 0.24–0.44; e 0.65; L 0.30–0.50; L1 0.40–0.60; L2 0.50–0.70 mm.
- Thermal (DS p.3, Table 3 and footnote 2): R_thJC 1.4 typ / 2.4 max K/W. "Device on PCB, minimal footprint" R_thJA max 62 K/W. "Device on PCB, 6 cm² cooling area" max 60 K/W.
  - Footnote 2: "Device on 40 mm x 40 mm x 1.5 mm epoxy PCB FR4 with 6 cm2 (one layer, 70 µm thick) copper area for drain connection. PCB is vertical in still air."
  - Table 2: I_D 9 A at T_A=25 °C, R_thJA=60 K/W; P_tot 2.1 W at T_A=25 °C, R_thJA=60 K/W.
- Thermal vias, copper-area guidance beyond the 6 cm² drain condition, Kelvin-source notes: **none found in the data sheet or footprint drawing** (searched pp.1–11; the package has no Kelvin pin).

## Q901/Q902 Vishay SI2319DDS-T1-GE3 (SOT-23)
- Doc: `SI2319DDS-T1-GE3.pdf`, Vishay 79400, S24-0965 Rev. B (23-Sep-2024), 9 pp.
- Thermal (p.1): R_thJA typ 100 / max 130 °C/W (t ≤ 5 s); R_thJF (drain) 60/75 °C/W steady state. Note b: "Surface mounted on 1" x 1" FR4 board". Note d: "Maximum under steady state conditions is 175 °C/W". Transient-thermal figure (p.6): "Per Unit Base = RthJA = 175 °C/W", "Surface Mounted".
- Package (p.7): "SOT-23 (TO-236): 3-LEAD", Vishay doc 71196.
- Land pattern: **the PDF's pad page (p.8) is "Recommended Minimum PADs for PowerPAK 8 x 8L Single" (doc 67477, rev 08-Apr-15), the wrong package, not usable for SOT-23.** No SOT-23 pad dimensions in the document. Mark as no maker guidance obtained (Vishay's separate SOT-23 pad doc not fetched).

## Q1001/Q1002/Q1101/Q1102 Diodes DMN61D8L-7 (SOT23)
- Doc: `DMN61D8L-7.pdf`, Diodes DS37630 Rev. 4-2 (June 2018), 9 pp.
- Suggested Pad Layout (p.8, SOT23): "Please see http://www.diodes.com/package-outlines.html for the latest version." C 2.0, X 0.8, X1 1.35, Y 0.9, Y1 2.9 mm (X = pad width, Y = pad length, C = pad-pair centre spacing, X1 = pitch-direction span of the two lower pads, Y1 = overall height; drawing).
- Thermal (p.2, SOT23): R_θJA 321 °C/W (Note 5) and 208 °C/W (Note 6). Note 5: "Device mounted on FR-4 PCB, with minimum recommended pad layout." Note 6: "Device mounted on 1” x 1” FR-4 PCB with high coverage 2oz. copper, single sided."
- (The same page also shows a TSOT26 pad layout, not our package.)

## Q803/Q1003 onsemi BSS138LT1G (SOT-23)
- Doc: `BSS138LT1G.pdf`, onsemi BSS138LT1/D Rev. 15 (September 2026); case drawing p.7 = onsemi 98ASB42226B, "SOT-23 (TO-236) 2.90x1.30x1.00 1.90P, CASE 318, ISSUE AU, DATE 14 AUG 2024".
- "RECOMMENDED MOUNTING FOOTPRINT" (p.7, drawing): overall 2.90; 3X 0.95 (pad length); 3X 0.56 (pad width); 0.95 pitch. Note: "For additional information on our Pb-Free strategy and soldering details, please download the onsemi Soldering and Mounting Techniques Reference Manual, SOLDERRM/D." (SOLDERRM/D not fetched.)
- Thermal: R_θJA 556 °C/W, P_D 225 mW (page 1); no stated board condition in the text I extracted.

## Q903/Q904 onsemi MMBT3904LT1G (SOT-23)
- Doc: `MMBT3904LT1G.pdf`, onsemi MMBT3904LT1/D Rev. 15 (September 2026). Case drawing is the same number, 98ASB42226B (CASE 318, issue AU), so the footprint above applies; ⚠️ I viewed the BSS138 copy of the drawing, not the MMBT3904 copy.
- Thermal (p.1): R_θJA 556 °C/W on "FR- 5 Board (Note 1)", P_D 225 mW; 417 °C/W on "Alumina Substrate, (Note 2)", P_D 300 mW. Note 1/2 text not extracted.

## Q401 Diodes FCX491ATA (SOT-89)
- Doc: `FCX491ATA.pdf`, Diodes DS33055 Rev. 6-2 (January 2024), 7 pp.
- Suggested Pad Layout (p.6, SOT89): "Please see http://www.diodes.com/package-outlines.html for the latest version." C 1.500, G 0.244, X 0.580, X1 0.760, X2 1.933, Y 1.730, Y1 3.030, Y2 1.500, Y3 0.770, Y4 4.530 mm (letters per drawing).
- Thermal (p.2): R_θJA 125 °C/W, R_θJL 10.01 °C/W. Note 5: "For a device surface mounted on 15mm X 15mm FR4 PCB with high coverage of single sided 1 oz copper, in still air conditions". Note 6: "Thermal resistance from junction to solder-point (on the exposed collector pad)."

## J201 Hirose FH12-12S-0.5SH(55)
- Doc: `FH12-12S-0.5SH.pdf`, Hirose FH12 series catalog (©2026, 20 pp; sources.csv says contents as of 01/2017), p.10 "Recommended FPC/FFC dimensions and Land/Metal Mask dimensions, 0.5mm Pitch Product, Bottom Contact Type". 12 contacts row:
  - FPC/FFC: A 5.5, B 6.5 mm. FPC conductor 0.3±0.05 wide, 0.5±0.05 pitch, 0.5±0.1 edge margin; FPC thickness 0.35±0.03, FFC 0.3±0.03. "*Set the stiffener thickness to 0.188 (7.5mil) min."
  - Land: A 5.5, B 11.1, C 7.5 mm. Land width 0.3±0.03 (metal mask 0.25±0.03), pitch 0.5; "Recommended metal mask thickness : 0.15mm". Other dims on the drawing: 0.5±0.05 (end), 2.2±0.1, 1.5±0.1, 1.3±0.1, B±0.1, C±0.1 (positions ⚠️ re-read on the image).
- Insertion side / orientation: catalog pp.14–16 (insertion text) say "Fully insert the FPC/FFC parallel to mounting" and "insert perpendicularly"; the SH type is bottom-contact (conductors face the board). ⚠️ I did not extract the exact keep-out sentence; none found for component keep-outs near the actuator.
- Reflow profile and manual solder (350±10 °C) on p.5 / profile page; "Land dimensions" noted with the profile.

## J202–J208 Molex Mini-Fit Jr 5569 right-angle with pegs (0039300080 / 060 / 040 / 020)
- Doc: Molex product customer drawing **55690002-SD, Rev A2, status Production, approved 2026-06-25/29, sheet 1 of 4** ("MINI-FIT JR RIGHT ANGLE HEADER ASSEMBLIES WITH MOUNTING PEGS"), saved as `039300020_sd.pdf`. It covers all sizes 2–24 circuits. The per-MPN sales drawings for 0039300080/060/040 could not be downloaded: molex.com returned no data (http 000) over curl, also via the DigiKey DatasheetUrl (`molex.com/en-us/products/part-detail/39300080?display=pdf`). Use this one sheet for all four.
- Recommended hole layout (sheet 1, "RECOMMENDED HOLE LAYOUT FOR .070/(1.78) MAX. THICK P.C. BOARD, VIEWED FROM COMPONENT SIDE"), mm (inch):
  - Circuit holes: Ø1.80±0.05 (.071±.002) DIA.
  - Pitch along the row and row spacing: 4.20±0.10 (.165±.004) NON-ACCUM.
  - Peg holes: Ø3.00±0.05 (.118±.002) DIA.; 6-circuit and larger: two pegs on the row line 'B' ±0.10 apart (table: 6 ckt B 8.4, 8 ckt B 12.6 mm; "A" 13.8 / 18.0 mm housing).
  - 4-circuit view: pegs: one 3.00 hole offset 2.10±0.08 (.083) from the circuit column and 7.30-type offset (view shows .165 column to column); 2-circuit view: 5.50±0.10 (.217) and 7.30±0.08 (.287) distances from the circuit holes to the peg hole (⚠️ re-read: which dims belong to which hole).
- Housing outline (p.1): width of a 2-row housing 9.6 (.38); overall depth 23.50 REF; "13.80 REF (MATED HEIGHT TO THE TOP OF BOARD)"; solder tail length 3.6±0.76; peg standoff 0.40 (.016)/ 2.9 etc.
- Notes: "10) PARTS ARE NOT DESIGNED FOR CURRENT SHARING." "9) CONNECTORS ARE NOT TO BE MATED AND UNMATED WHILE LIVE." Product spec PS-5556-001 (not fetched). Mating: "PART MATES WITH MINI-FIT JR. RECEPTACLE SERIES 5557."
- Keep-out / component-free zone around the housing: **not given** on this sheet.

## J601 GCT USB4105-GF-A
- Docs: `USB4105-GF-A_dwg.pdf` = GCT drawing USB4105, B4, 4th October 2019 (rev 18/12/23), sheet 1/2; `USB4105-GF-A_spec.pdf` = spec Rev A3 (27/02/23).
- "Recommended PCB Layout, As viewed from component side, Tolerance: ±0.05mm" (drawing): signal pads 8x 0.30 wide, 4x 0.60 wide, 0.50 pitch; row spans 3.50 / 4.80 / 6.40 / 8.64; pad length 12x 1.15; 2x Ø0.65 plated holes; shell slots 2x 2.10×1.70 (upper pair) and 2x 1.80×1.40 (lower pair); lower tabs 4x 0.60, 4x 1.00; 5.78 between the lower slots; distances from the PCB edge 2.60 / 3.68 / 4.18. ⚠️ which of the slot dims is length vs width needs the image. Mating-side stake length "S": 0.95/0.60/1.20 mm options ("(0.95mm stake shown)").
- Part height 7.35, width 8.94, body 8.64 wide. "Solder Area" hatched, "Component Outline" dashed.

## F201/F202 Keystone 3517 fuse clip (5×20 mm fuse)
- Docs: `K75p52.pdf` (catalog p.52, part details) and `K75p54.pdf` (p.54 "FUSE CLIP LAYOUT & MOUNTING DETAILS"; new file; also pages p55, p56 saved, not relevant to 3517).
- p.54: "NOTE: ALL MOUNTING DIMENSIONS ARE FOR REFERENCE ONLY. PLEASE VERIFY YOUR FUSE LAYOUT PRIOR TO FABRICATION."
- 3517 mounting detail: four holes of .067 [1.70] DIA.; .266 [6.8] between the two legs of a clip (end hole spacing as drawn); 'L' DIM. for "5mm × 20mm" = .910 (23.1) mm, for 2AG = .723 (18.1). ⚠️ re-read whether L is measured between the inner legs of the two clips.
- p.52: 3517: 2AG/5 mm PC clip, ".020 (.51) Brass, Tin Plate", UL rating 15 A; leg dims A .060 (1.5), B .060 (1.5).

## Schurter 0001.2511 / 0001.2507 (SPT 5×20)
- Doc: `SPT_5x20.pdf` (Schurter datasheet, 3 pp.). It states fuse size only: "ø 5.2 +0.1/-0.2 × 20 ±0.5 mm" (body 10 ±0.2 shown for the length mark). **No PCB or clip layout rules.** Pigtail version is `SPT_5x20_Pigtail.pdf`.
