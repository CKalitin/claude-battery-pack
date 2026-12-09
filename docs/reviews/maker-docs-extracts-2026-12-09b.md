# Maker-document extracts, 2026-12-09b (helper main-battery-maker-rows2)

Read-only extraction through Claude in Chrome. No PASS/FAIL judgement. Companion to `maker-docs-extracts-2026-12-09.md`.
Coverage: rows 1, 2 and 4 were worked. Rows 3, 5, 6, 7, 8 and 9 were NOT attempted in this pass (stopped early); the 12-09 file still holds for them.

## 1. Blue Sea 5191 / 2151 MRBF terminal fuse block (partly found)
URL: https://www.bluesea.com/products/5191/MRBF_Terminal_Fuse_Block_-_Fuse_Block_Only (opened in Chrome 2026-12-09).
"Specifications" tab, verbatim table text: "Maximum Amperage 300A", "Maximum Voltage 58V DC", "Terminal Stud M8 (5/16")", "Maximum Torque 75 in-lb (8.47 Nm)", "Weight 0.16lb (0.07 kg)".
"Installation" tab: only two image links, no text, no PDF:
- "Mounting Diagram" https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/mounting_diagram/5191_drawing.jpg
- "Dimensioned Drawing" https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/dimensioned_drawing/5191.jpg
Mounting diagram (opened, one image covering 5191 and 2151), all text on it, verbatim: "5/16'' ring terminal", "Mounts on 3/8'' (M10) terminal stud", "5191", "2151". The picture shows the ring terminal on the stud above a washer and nut, and the block's own stud (not labelled with a stack order) sitting on the foot. No stack-order words, cover, or torque text. 
NOT FOUND: written installation sheet (stack order, insulating cover, mounting torque). No PDF on the page.

## 2. MRBF terminal torque (found, Eaton web page)
Eaton "Marine rated battery fuse (MRBF)", https://www.eaton.com/us/en-us/catalog/emobility/marine-rated-battery-fuse.html (opened in Chrome 2026-12-09; page date not shown).
Verbatim specification list item: "Torque Rating: Maximum 12 N•m (106 in-lbs)".
Eaton's page links catalogue PDFs ("Low voltage power distribution, conversion…", "Specialty vehicle low voltage power distr…", "Low-Voltage Commercial Vehicle Catalog"); not opened. Blue Sea's block page (row 1) gives 75 in-lb (8.47 Nm) for its own M8 stud.

## 4. Linx CSI-RGFB-300-UFFR coax pigtail (found; bend radius NOT on the drawing)
Document: TE/Linx drawing "CABLE ASSEMBLY, U.FL TO FEM BLKHD RP-SMA, 1.13mm CBL", dwg no. "CSI-RGFB-ccc-UFFR-p", rev D, sheet 1 of 1, drawn 14-APR-15 (read by eye from the drawing, small print).
URL: https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=CSI-RGFB-300-UFFR&DocType=Data%20Sheet&DocLang=English&DocFormat=pdf&PartCntxt=CSI-RGFB-300-UFFR (linked from https://www.te.com/en/product-CSI-RGFB-300-UFFR.html as "ENG_DS_CSI-RGFB-300-UFFR_D.pdf"). Note: the get_page_text tool returned nothing from the PDF viewer; the text below was read by eye from screenshots at low zoom.
Notes, as read:
- "7. TORQUE SPECIFICATIONS: - BULKHEAD MOUNTING NUT TORQUE: 7 TO 10 in-lbs. - RECOMMENDED MATING TORQUE: 7 TO 10 in-lbs."
- Bulkhead thread "1/4 - 36UNS - 2A THREADS"; recommended mounting hole drawn as ø0.26 [6.5] with a flat dimension 0.24 [6.0].
- Cable: "1.13mm COAXIAL"; the 300 mm part is "CSI-RGFB-300-UFFR", "300mm ± 4.5mm".
- Drawing note on assembly: "CONNECTORS TO BE ORIENTED WITH U.FL CONNECTOR MATING FACE 90° CLOCKWISE FROM BULKHEAD CONNECTOR THREAD FLAT FACE" (small print, partly legible).
- No minimum bend radius text anywhere on the drawing (only "MINIMUM FREQUENCY RANGE: DC TO 3GHz.").
NOT FOUND: minimum bend radius for this part. ANT-2.4-LCW-RPS datasheet mounting/torque text: not attempted.

## Rows not attempted
3 (TE V23134 connectors datasheet), 5 (Essentra/Keystone/Davies), 6 (M4 nyloc), 7 (DIN 127 B), 8 (MEAN WELL NPB-360 manual), 9 (Anderson SB175 D-flat orientation).

## Follow-up pass (3 rows asked by team-lead): all NOT FOUND
- (a) Row 3, TE "Connectors for Mini ISO Relays" (bracket screw size, 6.3 mm tab): NOT PUBLISHED / NOT FOUND this pass. Tried in Chrome: te.com DocumentDelivery URL with DocNm=Connectors_for_Mini_ISO_Relays (shows "SITE UNAVAILABLE", the guessed document name is probably wrong); te.com search "mini iso relay connector" (results page gave no usable product links via the page tools). The correct TE document number was not identified.
- (b) Row 4, Linx ANT-2.4-LCW-RPS datasheet (mounting/mating torque): NOT FOUND. Tried: te.com/en/product-ANT-2.4-LCW-RPS.html (no product page; generic TE page), TE DocumentDelivery with DocNm=ANT-2.4-LCW-RPS (generic TE error page), te.com search q=ANT-2.4-LCW-RPS ("0 Results"). Part may be listed under a different TE part number.
- (c) Row 9, Anderson 180BBS drawing (D-flat side vs housing latch): NOT FOUND. Tried: andersonpower.com search q=180BBS and /us/en/products/180BBS.html (both "Page not found"). No drawing opened. The 12-09 file already holds the 1S6498 D-hole dimensions.
