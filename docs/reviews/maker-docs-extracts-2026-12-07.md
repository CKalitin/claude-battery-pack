# Makers' documents: extracts for the OPEN rows in docs/maker-rules.md (2026-12-07)

Helper: main-battery-maker-docs (Sonnet). Read-only; nothing else in the repo was changed. Not committed.
Text was extracted with pdftotext. Working copies are in `/tmp/claude-1001/s/maker-docs/` (temporary).
**Blocked sites:** these maker sites refuse automated download:
- we-online.com (Akamai "Access Denied");
- linxtechnologies.com / te.com (Akamai);
- bluesea.com (Cloudflare challenge);
- mouser.com datasheet mirror.

No browser and no login were used, as instructed.

## CONFLICTS (maker's words contradict our value or our citation)

1. **GV14 is hung from its studs, but Sensata's only mounting for the upright unit is M5 screws through the base flange.**
   - Source: Sensata GV14 datasheet, Rev 28-Apr-2022, p. 3. It says "Upright Mounting / M5 or No. 10 Screws / Torque 1.7-4 Nm [15-35 in-lb]", and the flange holes are "Ø5.8" at 68.3 mm.
   - The sheet also says "Follow proper mounting instructions including torque values" (p. 6, warnings).
   - Nothing in the sheet allows the 0.44 kg body to be carried by the M8 power studs.
   - Our design: "body carried by the studs on the bay copper; no flange screws".
   - Suggested verdict for both the support row and the flange-screw row: **FAIL**, unless main-battery adds two M5 flange screws at 1.7–4 N·m or gets a written OK from Sensata.
2. **GV14 stud length: the drawing does dimension it, and it is 16.8 mm, not the "≈ 15.9 mm scaled".**
   - On p. 3 the stud tip is at 72.5 mm and the terminal face at 55.7 mm, so the stud is 72.5 − 55.7 = 16.8 mm (±0.5 on each dimension).
   - Thread past the nut = 16.8 − (3.175 Cu + 2.0 disc + 8.0 nut) = **3.6 mm**, not 2.5–2.7 mm. This is better than we assumed, so it is not a failure, but the cited value is wrong.
   - The 12.7 mm dimension on the same view is the base flange height, not the stud.
3. **EVE pole torque: rev D gives 6 N·m, not the 8 N·m in our row.**
   - PBRI-LF105-D06-01 rev D (2022.11.08), §3.1 Table 3, "Parameter of Al Busbar Welding": "Max Torque Force on Poles 6 N·m — Max torsion, non-loosen".
   - Our interim 4 N·m is still below 6 N·m.
4. **EVE table numbers differ between revisions.**
   - Rev D (the copy read here): Table 17 is the compression-force limit (3–5 kN, max 7 kN) and Table 18 is the expansion force (EOL ≤ 30 kN).
   - Our rows cite rev E "Table 17" for EOL swelling, and cells.md cites rev E "Table 16" for "3–7 kN".
   - **Rev D says the normal compression force is 3–5 kN and "cannot exceed 7 kN, otherwise the cell may be damaged".** The repo's "recommended 3–7 kN" merges the recommended range with the maximum.
   - Re-check against rev E before citing table numbers.
5. **PEM near a bend: PEM says "all holes should be punched after bending".**
   - Source: PEM Tech Sheet "C/L To Edge" (© 2019, Rev 4/19), p. 1.
   - SendCutSend cuts the holes flat, before bending. Our holes are ≥ 9.97 mm (S-M3) and 8.65 mm (FH-M3) from the bend line, so they are well outside the bend radius, where PEM's concern (an out-of-round hole) applies.
   - The *location* rule passes. The *process* wording does not match how SendCutSend works; main-battery should note it as an accepted deviation, or check hole roundness on the first parts.

## Rows

| # | Part | Rule | Maker's exact words | Source (doc, rev/date, page/table) | URL | Suggested verdict vs our value |
|---|---|---|---|---|---|---|
| 1 | CELL | Terminal nut torque (Docan M6 studs) | EVE: "Max Torque Force on Poles 6 N·m … Max torsion, non-loosen" (under "Parameter of Al Busbar Welding"). Docan's test report has no torque. | EVE PBRI-LF105-D06-01 **rev D** (2022.11.08), §3.1 Table 3. Docan_EVE_LF105_test_report.pdf (MB-5): no torque found | https://www.rcscomponents.kiev.ua/datasheets/PBRI-LF105-D06-01-2022-1.pdf (EVE's document on a reseller host) | **still OPEN**: Docan publishes no nut torque for its welded studs. Our 4 N·m is ≤ EVE's 6 N·m pole-torsion limit, so add 6 N·m as the upper bound. Rev E not re-read |
| 2 | CELL | EOL swelling force | Table 18 "Cell expansion force parameter": "Expansion Force BOL ≤ 3 kN, EOL ≤ 30 kN" | EVE PBRI-LF105-D06-01 rev D (2022.11.08), §8.3.2 Table 18, p. 32 | as row 1 | **still OPEN** (the maker value is confirmed, 30 kN). Rods proof 36 kN ≥ 30 kN passes; the end plates at the nuts are not modelled (review M1). Fix the table number per conflict 4 |
| 3 | CELL | Fixture preload / compression | Table 3: "Grouping Initial Preload 3000 N … It can bear 7000 N within 2 min". Table 17: "Compression force 3 kN ~ 5 kN; Normal bearing maximum compression force 7 kN … the compression force of the cell cannot exceed 7 kN, otherwise the cell may be damaged." Tests use "300 kgf ±20 kgf" initial compression | EVE PBRI-LF105-D06-01 rev D (2022.11.08), §3.1 Table 3; §8.2 Table 17, p. 30 | as row 1 | **still OPEN**: our rods are "set by stack length, not torque", so no preload value is computed against 3–5 kN (max 7 kN). Needs a computed preload. Note: EVE's EOL ≤ 30 kN in a rigid fixture is far above its 7 kN normal max |
| 4 | ROD | M6 A4 nyloc prevailing torque, first assembly max | Not obtained. DIN 985 / ISO 7040 / ISO 10511 / ISO 2320 are paid standards and no maker sheet was found | none | none | **still OPEN** |
| 5 | CELL-HW | DIN 127 M6 split washer | Not obtained (DIN 127 is a paid, withdrawn standard; no maker note found against soft terminals) | none | none | **still OPEN** |
| 6 | MODULE-HW | Würth 971250477 male thread, torque | Not obtained: we-online.com returns "Access Denied". The search found no other copy of the 971250477 sheet | none | https://www.we-online.com/components/products/datasheet/971250477.pdf (blocked) | **still OPEN** |
| 7 | LED-MOUNT | Würth 971100324 male thread, torque | Not obtained (same block) | none | https://www.we-online.com/components/products/datasheet/971100324.pdf (blocked) | **still OPEN** |
| 8a | NYLON | Essentra CBTS150A thread depth | Not obtained from Essentra. The CBTS drawing exists only on Mouser (blocked), and a search snippet shows a "6REF" dimension that we could not attribute | none | https://www.mouser.com/datasheet/2/990/CBTS_Technical_Drawing-1697053.pdf (blocked) | **still OPEN**. If 6 REF is the thread depth, our 6.4 mm engagement would FAIL |
| 8b | NYLON | Nylon M3 screw/standoff torque | Not obtained | none | none | **still OPEN** |
| 9a | GV14 | Power stud torque | "Upright Mount Power Connection / Silver Plated Copper M8x1.25 stud / Stainless M8x1.25 flanged nut / Torque 10 Nm [90 in-lb] max" | Sensata GV14 datasheet Rev:28-Apr-2022, p. 3 (local: pcb/lanes/pcb/bms/design/datasheets/GV141BAX.pdf) | www.sensata.com (GV14 series) | PASS (already PASS; re-confirmed: 8 ≤ 10 N·m) |
| 9b | GV14 | Stud thread past the nut | Stud tip "72.5" mm and terminal face "55.7" mm, so the stud is 16.8 mm (all dims ±0.5 mm) | as 9a, p. 3 (upright mount view) | as 9a | **PASS** if the stack is 13.175 mm: 3.6 mm past the nut (≥ 1 pitch, 1.25 mm, even at −1 mm tolerance). Replace "scaled ≈ 15.9" with "16.8 (72.5 − 55.7)". See conflict 2 |
| 9c | GV14 | Support: may it hang from its studs? | No such allowance. Mounting is "Upright Mounting / M5 or No. 10 Screws / Torque 1.7-4 Nm"; warnings: "Follow proper mounting instructions including torque values" | as 9a, p. 3 and p. 6 | as 9a | **FAIL**: conflict 1 |
| 9d | GV14 | Flange / mounting screws | "M5 or No. 10 Screws / Torque 1.7-4 Nm [15-35 in-lb]"; flange holes "Ø5.8", centres 68.3, flange 80.5 long; "brass mounting inserts" (p. 1) | as 9a, p. 1 and p. 3 | as 9a | **FAIL** against "flange not screwed". It passes once 2 × M5 at 1.7–4 N·m are added |
| 9e | GV14 | Coil connector mating | GV141BAX = upright (1), 12 V dual coil (B), "A: Flying leads 38 cm (15 in)", no aux (X). "Red Lead = X1(+) / Black Lead = X2(-)". No connector is supplied, so the mate is whatever we crimp onto the leads | as 9a, p. 3 and ordering options p. 5 | as 9a | **PASS (rule = maker's lead spec)** if C04 terminates 38 cm flying leads, red to X1+. The maker gives no connector rule |
| 9f | GV14 | Contact face at the studs | Only "Silver Plated Copper M8x1.25 stud" with a "flanged nut"; nothing on lug or bar faces | as 9a, p. 3 | as 9a | **still OPEN**: not published |
| 10a | MRBF-BLOCK | Stud torque, stud size, hole, stack order, cover | Not obtained from Blue Sea (bluesea.com blocks curl with a Cloudflare challenge). A search summary of the 5191 page gives "75 in-lb (8.47 Nm)" and an "M8 (5/16")" fuse stud, and says it fits a 3/8" (M10) stud. Not read on the page itself | bluesea.com 5191 / 2151 product pages: not opened | https://www.bluesea.com/products/5191 | **still OPEN**. The search summary's notes: "only one circuit connection to a Terminal Fuse", and "if the ring terminal makes contact with the terminal fuse stud, the fuse is bypassed". Check both against our stack when the page is read |
| 10b | MRBF-FUSE | Fuse tab torque | Not obtained (Eaton/Blue Sea MRBF sheet not downloaded) | none | none | **still OPEN** |
| 11a | SB175 | 180BBS stud torque | "Part number 180BBS includes lock nuts … See Busbar contact drawing on website"; no torque. Drawing 1S6498 not found anywhere online; the search found no document with that number | Anderson DS-SB175 REV C6 (2018-0054), p. 2 | https://www.andersonpower.com/product/sb175-powerpole-180-silver-plated-busbar-contacts/ (CAD only) | **still OPEN** |
| 11b | SB175 | Contact retention in the housing | "Min. Contact / Spring Retention Force: 150 lbf / 667 N"; "Avg. Mating / Unmating Force … 25 lbf / 111 N" (2 pole) | Anderson DS-SB175 REV C6, p. 3 | local /home/claude/reviews/maker-rules-sources/sb175.pdf | **still OPEN**: retention is given, but the insertion method isn't, and there is no our-value to compare |
| 11c | SB175 | Housing mounting; mating clearance | p. 5 offers a "Manual Release Bracket - Mounting Side / Mounting Plate" accessory; no panel cut-out or front clearance found in rev C6 | Anderson DS-SB175 REV C6, p. 5 | as 11b | **still OPEN**: our housing hangs on the two 180BBS studs, a method the sheet neither shows nor forbids |
| 12a | RELAY | V23134 bracket and 6.3 mm tab | Mechanical data: "Terminal retention pull force 100N, push force 100N; resistance to bending … 10N; torque 0.3Nm"; "Terminal type plug-in, QC/PCB". B1052-C642 = "Bracket … 12VDC … Plug-in, QC". The text gives no bracket screw size or torque, and the tab width is only on the drawing (not extracted) | TE V23134 F4 datasheet 02-2017, Rev. 0217, p. 2 (mechanical data), p. 3 (dimensions), p. 4 (ordering) (local: pcb/lanes/pcb/bms/design/datasheets/V23134-B1052-C642.pdf) | www.te.com | **still OPEN**. The 0.3 N·m is the terminals' torsion resistance: the receptacle push-on must not twist the tabs |
| 12b | PP45 | Housing named by MEAN WELL | Already quoted in the row ("Mating Housing 1327 … Terminal 261G2-LPBK"). The contact sheet wasn't obtained | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 | local nts400p.pdf | **still OPEN** (contact P/N and crimp sheet) |
| 12c | CHARGER | NPB-360 case screw depth, terminal torque | The local spec contains no torque value and no max screw depth (grep for torque/kgf/Nm/screw found nothing). Only "PGG2MHS012D … 4pcs/per model" bracket, and a "(Terminal Block Type)" variant | MEAN WELL NPB-360-SPEC 2026-07-06 | local npb360.pdf | **still OPEN** (both rows): not published in the spec |
| 12d | INVERTER | "5cm" airflow note | Drawing text only: "10CFM FAN … R.C … 5cm … Air flow direction". The meaning isn't stated (it may be the recommended clearance at the fan end) | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 | local nts400p.pdf | **still OPEN** |
| 13a | ANTENNA | ANT-2.4-LCW-RPS torque | Not obtained (Linx/TE sites and Mouser blocked). The only figure found is for a different antenna, WRT-RPS: "BULKHEAD PLASTIC NUT TORQUE: NTE 4.0kgf/cm [5in/lbS]" (search snippet). That doesn't apply here | none | none | **still OPEN** |
| 13b | ANTENNA | CSI-RGFB coax min bend radius | Not obtained | none | none | **still OPEN** |
| 14a | PEM | S-M3 near a bend | "our self-clinching fasteners are designed to be installed into flat sheets. The fastener must be located outside the bend radius, so that the sheet is flat. Once the first two criteria are met, the fastener may be installed as close to the bend as the installation tooling will allow." Also "all holes should be punched after bending to prevent the hole from becoming out-of-round" | PEM Tech Sheet "C/L To Edge", © 2019 (file Rev 4/19), p. 1 | https://www.pemnet.com/wp-content/uploads/sites/2/2022/06/CLtoEdgeRev419.pdf | **PASS** on location: ≥ 9.97 mm to the bend line is far outside a ~1–2 t bend radius. Tooling clearance is on SCS. Punching after bending is a process deviation (conflict 5) |
| 14b | PEM | FH-M3-10 / FH-M4-12 in 1.6 mm 5052 | FH metric table: M3 "Min. Sheet Thickness 1 … Hole Size in Sheet 3 (+0.08) … Min. Dist. Hole C/L to Edge 5.6"; M4 "1 … 4 … 7.2". Type FH for "HRB 80 / HB 150 or less" (p. FH-3). Product pages: FH-M3 "REC. NUT TIGHTENING TORQUE 1.1 N·m, Torque-out 1.7 N·m (1.6 mm Aluminum)"; FH-M4 2.1 / 2.9 N·m (1.6 mm Aluminum). Note (3): "For more information on proximity to bends … see PEM Tech Sheet C/L To Edge" | PEM Bulletin FH (©2026 PennEngineering, PDF of 2026-11-12), p. FH-5 (metric table), p. FH-3 (hardness). pemnet.com product pages fh-m3-10 / fh-m4-12, read 2026-12-07, "Installation & Performance Data" | https://www.pemnet.com/wp-content/uploads/sites/2/2022/06/fhdata.pdf ; https://www.pemnet.com/products/product-finder/fh-m3-10/ ; https://www.pemnet.com/products/product-finder/fh-m4-12/ | **PASS** on sheet thickness (1.6 and 3.175 ≥ 1.0), edge distance (7.49 ≥ 5.6 for M3; 20.00 ≥ 7.2 for M4) and bend (8.65 mm, outside the radius). 5052 is far softer than HB 150. Hole Ø3.00 / 4.00 +0.08 must still be compared with the SCS cut size (not in the row). Torque rows: M3 nut ≤ 1.1 N·m |

## Rows not closed, and why

- **ROD nyloc, CELL-HW DIN 127:** paid standards; no maker sheet found.
- **Würth 971250477 / 971100324:** we-online.com blocks downloads (Access Denied); no other maker-hosted copy exists.
- **Essentra CBTS150A depth, nylon torque:** the drawing is only on Mouser, which blocks downloads; Essentra publishes no torque.
- **MRBF-BLOCK, MRBF-FUSE:** bluesea.com is behind a Cloudflare challenge; the Eaton sheet was not fetched. Needs a browser read of the 5191/2151 pages and their instruction PDFs.
- **SB175 1S6498:** the drawing number appears nowhere online; Anderson's product page gives CAD only.
- **RELAY bracket and tab width:** these are only on the TE drawing image (p. 3), not in the text; the screw torque is not published.
- **CHARGER depth and terminal torque, INVERTER "5cm", PP45 contact:** not in the MEAN WELL specs.
- **ANTENNA torque and coax bend radius:** the Linx/TE sites block downloads.
- **GV14 contact face:** not published.
- **CELL rows 1–3:** maker values found (rev D), but each still needs our own computed value (stud nut vs 6 N·m; end-plate stress; preload vs 3–5 kN). Rev E itself was not re-read.
