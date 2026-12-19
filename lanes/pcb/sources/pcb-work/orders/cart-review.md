# NextPCB cart review, current items (fresh read-only reviewer, 2026-12-04 ~18:45 UTC)

Nothing was paid, checked out, edited, deleted, ticked or messaged. The cart already had the BMS and LED groups ticked (6 items, $837.01 after the $400 promo) when I opened it; I left that alone.
Price-quote exports (NextPCB "BOM Quotation") saved to /home/claude/pcb-work/orders/quotes/bms-q.xlsx and led-q.xlsx (quote time 2026-12-05 00:00 their time).

## Files: all 7 stored files are byte-identical to the repo (md5)
Downloaded from the cart's own links (/uploads/... paths; they download without a login, FYI).
| Stored file | md5 | Repo |
|---|---|---|
| bms-gerbers.zip (ASA12 and T-AA8 point at the same file) | 3e4aad63be692462bf71ad104698f8f2 | bms/hw/fab ✓ |
| bms-bom-nextpcb.xlsx (T-AA8, B-AA8) | 0c577476464a8ab6bb02ad9523790eef | ✓ |
| bms-cpl-nextpcb.xlsx | d27cb70d98c028e9f7dbdb72ae595691 | ✓ |
| led-gerbers.zip | 709057002999010376f96b4e4ca6145f | led/hw/fab ✓ |
| led-bom-nextpcb.xlsx | 7586bb014e62dd5c34cafedb6039e924 | ✓ |
| led-cpl-nextpcb.xlsx | bbe051e2871e10be8bc02e9dec7de59b | ✓ |
| flex-gerbers.zip | 5684a9e9470dc79f002878261b235b03 | flex/fab ✓ |
Repo fab dirs clean in git (last change 8101794, 2026-12-03 21:34 UTC); board bms.kicad_pcb md5 d58df629 ✓.

## BMS rev C — FAIL (parts)
- **P-E115379ASA12** boards: $153.97, 4 days, Waiting for Payment. 4 layers, 213.4 x 75 panel (rails top & bottom 5 mm, 1x1), 5 pcs, TG150, 1.6 mm, black/white, 1 oz outer, **1 oz inner**, 4/4 mil, 0.2 mm, tented, ENIG 1 u", cross-outs accept, 100 % FPT, IPC 2, working Gerber not required, stack-up "No Requirement". Special request stored and correct (1 oz inner, black, rails, mask webs, U301/J601 land patterns, U501 EPAD vias open both sides). PASS.
- **T-E115379AA8** assembly: $443.09 list / $243.09 after promo, 3-5 days, Waiting for Payment. Turnkey, 2 pcs, top side, board breakout yes, IPC 2; Gerber/BOM/CPL as above. Special request stored and complete (178/66, no substitutes, CPL origin, K1101 DNP with paste, 3517 2 per fuse end stops out, glass fuses not fitted, U501 MSL 3 and EPAD vias, THT preheat, polarity list, genuine ST USBLC6). PASS.
- **B-E115379AA8** parts: **$144.44, 18 days, now priced and "Waiting for Payment"** — but the quote is built on substitutes, each with the NextPCB question "No stock, pls confirm if alternative is ok" and an empty "Customer Reply" column. Paying as is risks buying these:
  - **BLOCKER J202-J208 (all 7 Mini-Fit Jr headers, 5 lines: 0039300080/060/040/020):** quoted as **Molex 39000039 at $0.072** — that is the Mini-Fit Jr *female crimp terminal*, not a PCB header. Boards would come with no connectors.
  - **BLOCKER Q801/Q802 BSZ146N10LS5ATMA1 (100 V, TSDSON-8 FL 3.3x3.3):** quoted as **Infineon ISC018N08NM6ATMA1** — 80 V, PG-TDSON-8 (SuperSO8 5x6): different package, won't fit the footprint.
  - **BLOCKER Q1001/Q1002/Q1101/Q1102 DMN61D8L-7:** quoted as **Lewa Micro LWT1H10AM** (unknown part; pinout, Vth, ratings not checked).
  - MAJOR U601 USBLC6-2SC6: quoted brand **HXY** (clone), contradicts the "Genuine ST" note; HQ asks "confirm complete model and brand".
  - MAJOR U303 TLV1117LV33DCYR: quoted brand **DYW** (clone, no question raised).
  - MAJOR D301/D902 SMAJ15A-E3/61 Vishay → Brightking SMAJ15A/TR13 (protection part; fab-notes said no to another maker).
  - MAJOR C302/C303 TDK 4.7 uF 50 V X7R 1206 → CCTC TCC1206X7R475K500HT (DC-bias at 14.6 V unknown; buck input).
  - MAJOR R1311 Vishay CRCW08051M80FKEA (HV divider) → FOJAN FRC0805F1804TS (voltage rating/TCR unchecked).
  - MINOR R401-405 ERJ-PA3F20R0V → Vishay RCS060320R0FKEA (anti-surge 0.25 W, probably OK); R406/407 → CRCW0603100RFKEAHP (OK); R410 ERJ-P06F1000V → ROHM SDR10EZPF1000 (check 0.5 W); R902/906 27k → HKT RI0603L2702FT; R1008 15k → HKT RI0603L1502FT; Q903/904 MMBT3904 brand "BY".
  - MINOR 3517 clips: 4/board, plan 8, $2.60 each, 7-18 days, question "Please confirm footage" (footprint).
  - Exact matches: J601 USB4105-GF-A (GCT ✓), R1309/R1310 Yageo RC0805FR-072M2L ✓, U401 BQ7695204PFBR, U501 ESP32-S3-WROOM-1U-N8, U301, L301, U1201 etc. U301 (7-18 days) and 3517 (7-18) are the slowest lines.
  - Action: before paying, answer each substitution in the BOM quotation ("No: keep the customer MPN" for J202-J208, Q801/802, Q1001.., U601, U303, D301/D902; decide C302/303, R1311 and the resistor alternates), and get a re-quote. NextPCB would otherwise build with them (their reminder: confirmed orders may differ).
- MINOR: T-AA8 detail shows component/SMD-pad/plug-in counts 0 (form fields not filled); price may be revised at engineering review.

## LED REV B — PASS
- **P-E115379ASA13** boards: $88.43, 4 days, Waiting for Payment. 2 layers, 170 x 264.9 panel (rails left & right 5 mm = the 264.9 edges, 1x1), 5 pcs, TG150, 1.6, black/white, 1 oz, 6/6 mil, 0.3 mm, tented, ENIG 1 u", 100 % FPT, IPC 2. Special request stored (REV B no air holes, black both sides, NPTH sizes and 0.25 mm to copper to confirm, rails, fiducials, one origin, ask before change). PASS.
- **T-E115379AA9** assembly: $341.74 list / $141.74 promo, 3-5 days. Turnkey, 2 pcs, **double-sided**, breakout yes. Special request stored (623 placements, 6 lines, no substitutes, silk dot = VDD, reflow <= 240 C, 72 h / bake, J1 hand-soldered last with LED1/LED41/F1 shielded, rotations, origin). PASS.
- **B-E115379AA9** parts: $65.34, 18 days. All 6 lines quoted at the exact MPN/maker: SK6805-EC20 OPSCO 309/board (4-7 d), CC0603KRX7R8BB104 309, GRM31CZ71C226ME15L, RC1206FR-07820RL, Bel 0680H5000-05 (7-18 d), Molex 0039300040 (7-18 d). No questions. PASS.
- MINOR: hole density / test points read 0 (Gerber parse failed, options set by hand); component counts 0 on the assembly item. Price could move at review.

## Flex (P-E115379ASA14) — PASS on options; not payable yet
- $208.94, 7 days, now **"Under Review"** (fab-notes say Waiting for Payment; it changed). Flex 2 layers, 460 x 110.7, 5 pcs, no rails, 3/3 mil, 0.2 mm, ENIG 1 u", PI 25 um, adhesiveless RA, FPC 0.2 mm, coverlay 2 sides yellow, black silk, 1 oz, FR4 stiffener 0.2 mm + PI stiffener 0.175 mm (both "Required (auto-confirms after 7 days)"), adhesive backing not required, laser forming, 100 % FPT, working Gerber "Require Approval (manual only)", IPC 2. Special request stored and matches flex/fab/README.md (stiffener layers, 3.8 mm holes, thermoset, tip 0.30±0.05 with PI 0.175, tip width/fingers, necks 0.09 +0.015/-0.02 with measurement and reject > 0.105, no assembly, written confirmation of tip stack-up and neck width before production).
- MAJOR (process, not file): the written confirmation of tip stack-up and neck width doesn't exist yet; it's under review. Approve the stiffener/working-Gerber steps promptly after ordering, or the build waits 7 days.

## Not checked
- Shipping cost and the promo at checkout (not opened). Gerber content itself (already reviewed upstream; I only proved identity).
- One of my tabs (the cart, id 1981153695) dropped out of my tab group when I closed the other; it may still be open in Chromium on the cart page.
