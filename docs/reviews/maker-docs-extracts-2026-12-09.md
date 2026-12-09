# Maker-document extracts, 2026-12-09 (helper main-battery-maker-rows)

Read-only extraction; no PASS/FAIL judgement. Quotes are verbatim from pdftotext or the maker's web page. Values read off drawings are marked "read by eye".
Local copies are in `/home/claude/reviews/maker-rules-sources/` (outside the repo). Nothing in the repo was edited except this file.
Not found: rows 4 (partly), 5, 6 (PDF), 7 (bracket screw / tab), 8 (housing part), 10, 13 (torque) and 14 (thread depth / torque). See each row.

## 1. EVE LF105 spec, rev E (found)
Document: "Model LF105 Specification No. PBRI-LF105-D06-01 Version E", revision history "E 2023.05.31", 44 pages.
URL: https://www.promel.com.ua/info/attach/6479.pdf (mirror of EVE's PDF; EVE does not publish it openly).
Local: `EVE-LF105-PBRI-LF105-D06-01-revE.pdf`.

| Row | Exact quote | Where |
|---|---|---|
| Pole torque | "Max Torque Force on Poles … 6 N·m … Max torsion, non-loosen." | §4.1 "Welding Parameters Recommendation", **Table 7** "Parameters Table", "Parameter of Al Busbar Welding", p. 18 |
| Pole pressure (same table) | "Max Pressure Force on Poles 700 N … Max force in longitudinal direction, no deformation." | Table 7, p. 18 |
| Compression limit | "Recommend Compression Force 3000 N ~ 7000 N"; "Instantaneous Maximum Compression Force 10000 N"; "The compression force of the cell shall be no larger than 10000 N, otherwise the cell may be damaged." Test conditions: "Compression area 130.3mm × 195.5 mm", "Cell SOC 15%~40 %". | §4.4.2, **Table 16** "Cell compression force limit parameters", p. 27 |
| Swelling force | "Swelling force BOL ≤ 3000 N; EOL 80%SOH ≤ 30000 N"; "Customer shall fully consider the influence of the cell Swelling force when designing the module." | §4.4.3, **Table 17** "Cell Swelling force parameters", p. 27 |
| Fixture preload (test) | "fix the steel fixture with 6 M6 bolts to ensure that the initial preload of the cell on the fixture is 300 kgf ±20 kgf" | §3.3.1 "Ordinary Steel Clamp", p. 5 |

Differences from rev D (read 12-07): rev D has pole torque 6 N·m in Table 3, compression "3–5 kN, max 7 kN" in Table 17 and swelling in Table 18. In rev E the recommended compression is 3000–7000 N and the maximum 10000 N.

## 2. MEAN WELL NPB-360 (partly found)
Document: NPB-360-SPEC 2026-07-06 (`npb360.pdf`, local copy). URL: https://www.meanwell.com/ (spec PDF).
- Output terminal block screw torque: NOT FOUND. The spec has no torque text. The mechanical page only shows "(Terminal Block Type)" and "V+ V" marks. Tried: pdftotext of the whole spec for torque/screw/N·m. The installation manual is linked only as "http://www.meanwell.com/manual.html", which lists series pages (productManual.aspx); no NPB-360 manual PDF was located.
- Case-side M3 screw depth: the installation diagram (p. 7) shows only "M3*4" and "4*M3 L=5" (read by eye on the drawing text layer; "L=5" is the screw length given for the 4 bracket screws). No "maximum penetration depth" text exists.

## 3. MEAN WELL NTS-400P-112 (found)
Spec `nts400p.pdf` (NTS-400P-SPEC 2026-03-26), p. 6: the drawing text is "R.C … 5cm … 10CFM FAN … Air flow direction" with no explanatory note (the "5cm" sits beside the "10CFM FAN" label, drawn as a dimension from the fan side). The drawing ends with "INSTALLATION MANUAL Please refer to : http://www.meanwell.com/manual.html".
Installation text, from the user manual "NTS & NTU Series User Manual", "2026.03 Ver 12", https://www.meanwell.com/Upload/PDF/NTS,NTU-E.pdf (local `MEANWELL-NTS-NTU-user-manual-ver12.pdf`; the manual covers NTS-400P):
- Safety list: "Make sure the air flow from the fan is not obstructed at both sides (front and back) of the inverter. (Please allow at least 15cm of space)"
- §3.1: "NTS-450~3200/NTU-1200~3200 are design with built-in DC fan. Please make sure the ventilation is not blocked. We recommend that there should be no barriers within 15cm of the ventilating slits" ("Figure 3-1 set-up recommendation", >15cm either side).
- For the 250P/400P the manual says in the part list: "D Ventilation slits: The inverter requires suitable ventilation to work properly. Please make sure there is good ventilation and the lifespan of the inverter can preserved." (no distance given for NTS-250P/400P).
Note: the "5cm" on the drawing is not defined in either document.

## 4. Sensata GV14 / GV141BAX (found, already read 12-07)
Document: GV14 datasheet, © 2022 Sensata (`SENSATA-GV14.pdf`), p. 3 drawing notes:
- "Upright Mount Power Connection … Silver Plated Copper M8x1.25 stud … Stainless M8x1.25 flanged nut … Torque 10 Nm [90 in-lb] max"
- "Upright Mounting M5 or No. 10 Screws Torque 1.7-4 Nm [15-35 in-lb]"
- Stud tip 72.5 and terminal face 55.7 mm on the drawing (read by eye).
No lug or contact-face rule is given in the sheet. Not found: any text on conductor/lug requirements. Tried: full pdftotext search for lug, contact face, conductor, washer.

## 5. Blue Sea 5191 / 2151 installation instructions (NOT FOUND)
Product pages (opened in Chrome again 2026-12-09): the "Installation" tab (ref "Installation") has no PDF link; only "Mounting Diagram" and "Dimensioned Drawing" (images, already extracted 12-08). No written stack-order, cover or mounting-torque instructions found. The page gives "Maximum Torque 75 in-lb (8.47 Nm)" for the M8 stud (12-08 extract). Tried: product page tabs, FAQ page (12-08).

## 6. Eaton / Bussmann MRBF torque (no datasheet PDF found; web page found)
Eaton page "Marine rated battery fuse (MRBF)" https://www.eaton.com/us/en-us/catalog/emobility/marine-rated-battery-fuse.html (curl 403; content seen only via a web search summary, not opened by me): torque limit "12 N·m (106 in-lb)", stud M8. A retailer listing gives 106 in-lb too (not the maker).
Conflict to note: Blue Sea's block page says 75 in-lb (8.47 N·m) max for the same M8 stud.
Not a maker document: Eaton "Technical Data 10536" is for power-distribution blocks, not MRBF. Tried: Eaton content URLs (403 / 404), farnell 2899314 (wrong doc), Cooper Bussmann transportation catalog on octopart (garbled font, no MRBF torque text). Treat 12 N·m as unverified until the Eaton page is read directly.

## 7. TE V23134 F4 relay (partly found)
Document: "Plug-in Mini ISO Relays", "2023-03, Rev. 2303", V23134, https://datasheet.octopart.com/2-1393302-3-TE-Connectivity-datasheet-169019499.pdf (local `TE-V23134-F4-rev2303.pdf`).
- Cover codes: "1 Bracket at terminal 30 ISO"; packaging "Plug-in with bracket 200 pcs."
- Terminal retention: "pull 100N", "push 100N", "resistance to bending 10N"; "Terminal type Plug-in, QC/PCB".
- "Accessories: For details see datasheet Connectors for Mini ISO Relays".
NOT FOUND: bracket screw size or torque, and the tab width (6.3 mm). The datasheet has dimension drawings without text for these. Tried: Mouser and TE copies (Mouser PDF viewer has no text layer; Chrome download click was not approved here; te.com "SITE UNAVAILABLE"). The accessory datasheet "Connectors for Mini ISO Relays" was not opened.

## 8. Anderson SB175 (partly found)
`sb175.pdf`, "DS-SB175 REV C6", "2018-0054":
- "Min. Contact / Spring Retention Force … lbf 150 … N 667"
- 180BBS: "Busbar contacts are for mating with wire contacts only. Part number 180BBS includes lock nuts."; thread "1/4-20", mating force "High"; drawing label "#¼-20 THD".
- Housings are listed as 949 (red), 940, 941, 2-7252G11 (keyless); chemical-resistant types separate.
Already extracted 12-08: 1S6498 (D-hole Ø9.53, flat 8.20, torque 70 in-lb).
NOT FOUND: part number 6810G1 in DS-SB175 rev C6 (appears to be an SB120 part, per 12-08); any statement about D-hole flat orientation relative to the housing latch. Drawing 1S6498 text shows the D-hole dimensions only.

## 9. Anderson PP45 / 1327 housing / 261G2-LPBK (found)
Document: "DS-PP15/45 REV C4.3" (15693), https://el-supply.dk/upload_dir/shop/261G2-LPBK_eng_tds.pdf (local `ANDERSON-DS-PP15-45-revC4.3.pdf`), contact table p. 20:
- "Open 14 to 10 K* 2.1 to 5.3 Low 261G2-LPBK 261G2 0.20 5.08 Open Barrel Contact"
- "K* - For #10 AWG class K stranded wire or smaller. For larger wires use superflex contacts."
- Housing intro: "Wire sizes from #20 AWG (0.75 mm²) to #10 (6 mm²)"
- Tooling (p. 29): loose pieces "#10 / 14 5.3 / 2.1 … 261G2-LPBK 261G3-LPBK … 1309G3 or 1309G8 … Single" crimp (hand tool 1309G3 or 1309G8). "NOTE: Insertion / Extraction tool for PP15/45 contacts = 111038G2".
- "Use APP® recommended tooling only. Alternate tools may adversely affect the performance of our connectors along with UL and CSA recognition."

## 10. Linx CSI-RGFB-300-UFFR and ANT-2.4-LCW-RPS (NOT FOUND)
Tried: TE document delivery URL (curl 403; Chrome "SITE UNAVAILABLE"), alldatasheet (a short summary only). Web-search snippets for sibling parts only (not our part, unverified): "CABLE MINIMUM BEND RADIUS: R4.5-5mm" for CSI-SGFE-100-UFFR and "MINIMUM BEND RADIUS: 7.5 [.31"]" for CSB-RGFB-102-UFFR. The ANT-2.4-LCW-RPS datasheet was not obtained (Mouser PDFs block curl). No torque text seen.

## 11. Nyloc prevailing torque (found, distributor-published; M4 not found)
"Metric Nyloc Nuts - Basic Dimensions & Tightening Torques - DIN985", Hobson (a distributor): https://cdn.hobson.com.au/documents/htd-tightening-torque-din985-class10-2310121.pdf (local `HOBSON-DIN985-nyloc-torque.pdf`). Row "M6 … AF 10 … H 6.0 … Prevailing Torque 1st Install (max) Tpr 4.0 Nm". Note 2: "Prevailing torques used in this technical sheet are taken from ISO 2320 and are 50% less than those given by DIN 267-15." Table starts at M5 (2.1 N·m); there is no M4 row. M6 DIN 985 dims (Aspen): AF 10, e 11.05, H 6, M 4 (heights from ISO 10511 style, so thin nut).
M4: NOT FOUND in a maker sheet. A web-search snippet only (not verified) shows 0.28 N·m min for M4 from reseller pages.

## 12. DIN 127 B M6 (found, supplier sheet)
JC Fasteners "DIN 127 B SPRING WASHER FLT BLACK, Catalogue Datasheet U6D06", https://www.jcfasteners.com/wp-content/uploads/DIN-127B-Spring-Washer-FLT-U6D06-SS316-BLACK.pdf (local `JCF-DIN127B-spring-washer.pdf`). M6 row (item U6D0606000): d1 min 6.1, max 6.5; d2 max 11.8; height h 3.2–3.8; width b 2.35–2.65; thickness s 1.50–1.70 (mm). Not Bossard/Würth; Würth/Bossard sheets not obtained.

## 13. Würth 971250477 and 971100324 (found dimensions, no torque)
- 971250477: Würth drawing "WA-SSSIE Stainless Steel Spacer Stud with Metric Thread, int./ext.", created 2023-04-06, rev 1.0 (read by eye from the drawing): "M4 x 25,0mm SW 7"; male thread length 8.0 mm, body 25.0 mm, internal thread depth 5.0 mm (read by eye, small print). **This is M4, not M6.** URL https://www.mouser.com/catalog/specsheets/Wurth_Elektronik_971250477.pdf
- 971100324: Würth datasheet "WA-SBRIE Brass Spacer Stud", https://www.we-online.com/components/products/datasheet/971100324.pdf (opened in Chrome, 3 pages, p. 1 "Article Properties", read by eye): Length 10 mm, inner thread M3, outer thread M3, inner thread length 6 mm, outer thread length 6 mm, wrench 5.5 mm. Material "Brass", surface "Nickel (Ni)". Revision/date not legible.
- Recommended torque: NOT FOUND in either drawing/datasheet (p. 2–3 of 971100324 are cautions and packaging only).
Neither PDF was saved locally (Chrome PDF viewer; the Chrome download click was not approved here).

## 14. Essentra CBTS150A, Keystone 25535, Davies SH1003-J (NOT FOUND)
- CBTS150A: Richco/Essentra sheet "CBTS Metric Hex Threaded Standoff, Material: UL94 V-2 Nylon 6/6", 2013 (`RICHCO-CBTS-hex-standoff.pdf`): thread "M3", "CBTS150A … 45" (mm standoff height). The page has drawings without thread depth text and no torque. Essentra's own drawing is blocked.
- Keystone 25535: the Keystone catalog page (keyelco M65p25) is an image without a text layer; not read. Davies SH1003-J: not searched (budget). No torque found for any of the three.
