# Front LED board fab notes (draft, not released)

- 2 layers, FR-4 1.6 mm, 1 oz, black mask both sides ⚠️ (mask colour follows the BMS default), silk: white, capacitor outlines on the front, text on the back, ENIG ⚠️ (HASL alternative), min trace/space 0.20/0.20 mm: order **6/6 mil** (the quote form was set to 8/8, 0.203 mm, too tight), NPTH to copper 0.25 mm (confirm with the fab), min drill 0.3, min via 0.6/0.3.
- **No air holes since 2026-12-01** (Chris, MB-13). NPTH: 4 × Ø3.4 and 1 × Ø3.0 (J1 peg).
- PCBA: 309 pixels, 309 × 100 nF, R1, 2 × 22 µF, all on the front, two pixel rotations (0° and 180°): check the first article against the datasheet pin 1 (VDD).
- **Reflow peak ≤ 240 °C**; pixels MSL-sensitive: use within 72 h of opening, bake 60 ± 5 °C 24 h if not (Inolux v1.3 p 10-11).
- **F1 is now an SMD fuse on the front** (Bel 0680H5000-05, 2410, 2026-12-01): reflowed with the rest, no substitutes. JLCPCB has 0 stock; NextPCB 7-18 days.
- J1 (Mini-Fit 2x2) is on the back: through-hole after reflow, by the fab where offered. **Mask pixel 1 and pixel 41 (0.45 and 0.98 mm from J1 joints); iron limits (260 C, 5 s, Inolux p 12) apply to the pixels only. Shield F1 too when J1 is soldered (J1.4 annulus to F1.1 is 0.25 mm, same net) and inspect F1.1 after.**
- The **0680H5000-01** is the same silver-cap fuse in a 1000 reel: allowed.
- Panel: 5 mm rails on both 264.9 mm sides, mouse-bite tabs clear of the notches; 3 fiducials on the board (F.Cu 1 mm, mask 2 mm).
- Not checked by any fab: mask webs at 0.5 mm pads, J1 tails into the 3.0 mm diffuser gap.
- **Silk ≥ 0.15 mm** (2026-12-03, rigid DFM review #8: 635 strokes and texts raised from 0.12 mm; board md5 now b6aedb2c7e84e312ee6e14a864cb8030; copper, mask, paste, drill and outline Gerbers identical to 0b76eeb0). Mask webs ≥ 0.2 mm, Gerber-measured.
- **CPL origin** is the board's lower-left corner (aux origin) since 2026-12-03, as on the BMS: Gerbers, drills and CPL all plotted from it, all coordinates positive (was KiCad's page origin with Y negative, a NextPCB parser suspect, adversarial DFM note). J1 (bottom) is at rotation 180 and F1 at -90. `release_check.py led` checks that the Edge_Cuts Gerber and the CPL share the origin.
- **Order notes for the re-upload (2026-12-03):** "Add 5 mm breakaway rails on both 264.9 mm edges (0603 pads are 0.96 mm from them), or use your own rails. Top-side SMT reflow ≤ 240 °C; J1 (back) is the only through-hole part: hand solder after reflow, shield pixels LED1/LED41 and F1, trim J1 tails flush. Pixels (SK6805-EC20) are moisture-sensitive: use within 72 h of opening the bag, or bake 60 °C 24 h before reflow. CPL origin is the board's lower-left corner, the same as the Gerbers. No substitutes."

## Release claims (checked by `../bms/hw/gen/release_check.py led`)
- Placements: 623
- BOM lines: 6
- DNP: none
- Vias in pads: none
- Rails: 5 mm on both 264.9 mm edges (or the fab's own rails)


## NextPCB quote (2026-12-01, calculator plus files, no order)
5 boards 160 × 264.9 mm, 2 layer, black, ENIG 1 µ", 8/8 mil (should have been 6/6; re-quote at 6/6), 0.3 drill, assembled, files led-gerbers.zip (their parser failed to read it; parameters set by hand ⚠️), led-bom-nextpcb.xlsx, led-cpl.xlsx:
PCB 78.75 + BOM 413.98 + SMT 469.50 (269.50 after the 200 promo) = **962.23 list, 762.23 promo**, without shipping. J1 and F1 are pending (manual pricing). Assembly side "double-sided" because J1 and F1 are on the back. Build 65-78 working days, driven by IN-PI20TAT5R5G5B at 58-69 days from their source; other parts in stock.
- **Sponsorship not applied:** the sponsor deal (front board) is with [NextPCB sponsor contact]; this is the public calculator.
- **Lead-time fix:** supply the pixels (1545 for 5 boards; a distributor stocked enough on 2026-11-30) or ask NextPCB to; J1 and F1 can be hand-fitted.
In the NextPCB cart since 2026-12-01 09:12 (their time): NX-board1 (boards), NX-asm1 (assembly), NX-asm1 (parts); conflicts = ask; **not checked out**. J1 and F1 get priced within about 1 working day.

**Draft 4 (md5 9c3e5c4c, 2026-12-01): the NextPCB cart holds draft 3 files. Re-upload and re-quote at 6/6 mil before any order.** fab/ has led-assembly-front.pdf and -back.pdf.
**NextPCB finished (2026-12-01, draft 3 files, read from the cart, no checkout):** boards 78.75 + assembly 269.50 (469.50 list) + parts 448.29 (whole BOM, 413.98 before J1 and F1; whether both are in the 448.29 was not opened line by line ⚠️) = **796.54 promo, 996.54 list, before shipping.** Parts build time now **18 days** (the calculator had said 65-78 working days). Status: waiting for payment. Draft 4 files and 6/6 mil would need a re-quote before ordering.

**JLCPCB quote, SK6805-EC20 (2026-12-01, signed in, no cart item saved, no order):** 5 boards 160 x 264.88, 2 layers, black, ENIG, Standard PCBA top side, edge rails by JLCPCB, J1 and F1 left out. Boards 47.50 + parts 116.68 (pixels 106.88) + setup 25.75 + stencil 8.27 + feeders 6.20 + SMT 15.91 + packing 0.56 = **220.87 USD before shipping**; boards 3 days, assembly 3-4 days. All 8 BOM lines matched by MPN. Files: `fab-sk6805/` (BOM and CPL in xlsx; designators split under 2048 characters per cell). Pixel C2890036: 2,794 live stock, 2,400 orderable. JLCPCB reflow 255 +-5 C; pixel sheet: 260 C 10 s three times. **Before an order: pixel rotations in their viewer, power and idle current, J1/F1.**

**PCBWay quote, IN-PI20 pixel (2026-12-01, uploaded for review, no order):** cart items **PW-board11** (5 boards) and **PW-asm12** (assembly of 2), files led-gerbers.zip, led-bom.csv, led-cpl.csv, led-assembly-front.pdf of fab/ (IN-PI20TAT5R5G5B, not fab-sk6805/). State: "Subject to audit" on both, review 1-2 days. Options read back before saving: 2 layers, 160 x 264.9, 1.6 mm, FR-4 TG150-160, 6/6 mil, 0.3 mm hole, black, white, ENIG 1 u", tented, 1 oz, qty 5; turnkey, single pieces, both sides, 6 unique, 621 SMD, 0 BGA, 2 through-hole, no substitutes, sensitive parts = Yes (240 C peak, 72 h, bake 60 C 24 h; no price change), J1/F1 hand-solder note.
Calculator, USD, parts NOT included ("final price subject to review", no duty or VAT): boards 112.22 (3-4 days, min 5). Assembly 2 pcs 478.50 (239.3 each); 5 pcs 503.60 (100.7 each); 20 pcs 626.58. Member -5.91 / -6.16, DHL to Canada 40.28 (2-4 business days), order discount -30.00. **Total before parts: 595.09 (2 assembled), 619.94 (5 assembled).** Components cost 0.00, assembly time "?" in the cart: neither shown yet. Not priced: top side only; J1/F1 left out.
**BMS there, read 2026-12-01:** PW-board9 boards 117.70, 4-5 days, "Pass, Payment" (board files passed); PW-asm10 assembly 163.05, "Subject to audit", components 0.00, assembly time "?".

**Correction to the PCBWay note above (2026-12-01):** the uploaded parts list is `fab/led-bom.csv` with MPN **SK6805-EC20**; IN-PI20TAT there is only the package column. The helper that quoted it reported the pixel as IN-PI20.

**JLCPCB quote for 2 boards, SK6805-EC20 (2026-12-01 23:45 their page time 30 Nov, signed in, nothing in the cart, no order).** Files `fab-sk6805/` (draft 4, fuse still the old one). Read back: 160 x 264.88 (170 x 264.88 with rails), 2 layers, 1.6 mm, black, white silk, ENIG 1 u", tented, 1 oz, boards 5 (minimum), assembled 2, Standard, rails by JLCPCB, high-temp paste, no baking, no depanel, production file and parts placement confirmation both No. OSP instead of ENIG: bare boards 24.40 against 45.90 (before rails; not re-read with assembly on).

| USD | Top side, no J1, no fuse | Both sides, J1 fitted, no fuse |
|---|---|---|
| Boards (4.00 engineering + 21.80 ENIG + 21.70 board) | 47.50 | 47.50 |
| Setup | 25.75 | 51.50 |
| Stencil | 8.27 | 8.27 |
| Parts | 48.31 (pixels 620 pcs 42.78, 100 nF 3.20, 22 uF 2.23, R1 0.10) | 50.41 (J1 2 pcs 2.09) |
| Feeders | 6.20 | 6.20 |
| SMT | 6.42 | 6.42 |
| Hand solder + manual | - | 3.61 + 0.13 |
| Fixture | - | 16.54 |
| Packing | 0.52 | 0.52 |
| **Total before shipping** | **142.97** | **191.10** |
| Build time | boards 24 h + assembly 3-4 days (2-3 days: +49.63) | boards 24 h + assembly 4-5 days |

- Shipping: the quote page gives none for the assembled order (weight 2.47 kg). The form estimate for the bare boards was 30.40 UPS, 0.90 kg, 3-5 business days.
- The page did not split the 24 h board time from the rest of the schedule; "24 hours PCBA only" was the form default at 0.00.
- J1: **JLCPCB has two numbers for the Molex part. C429848 (0039300040): stock 0, "no longer manufactured", alternative C234187. C234187 (39300040): stock 39, 2x2, 4.2 mm, right angle, tin, wave soldering; matched as "JLCPCB" source, 2 pcs 2.0942.** Generic 5569-2x2 parts in stock (DLL C53198376 1395, hanxia C49010048 493) were only listed in search, drawings not opened.
- J1 was quoted from a scratch BOM/CPL (one row added: 39300040, C234187, x 59.1375, y -61, bottom, 180). J1's own rotation and the pegs in the viewer: not checked. Moisture, iron limits near pixels 1 and 41: not discussed with JLCPCB.
- Fuse Bel 0680H5000-05: C20040819, stock 0, pre-order min 13 pcs 9.35 (0.7189 each); 0680H5000-01 C20040818, stock 0. **No lead time shown before ordering; not ordered.** So no fuse in either quote.
- **Pixel rotation in the placement viewer (2D, top): matches.** LED1, 2, 5 (CPL 0) show + at bottom right, DI bottom left, DO top right, - top left = our pads 1 +5V, 4 DIN, 2 DOUT, 3 GND (SK6805-EC20 A2 p 4-5, netlist). LED22, 23, 30 (CPL 180) show + top left, - bottom right, DI top right, DO bottom left; the board's silk dot is at + in all six. **Trap:** JLCPCB's own magenta pin-1 dot sits at - (GND), opposite our silk dot (VDD), because their library numbers pin 1 there. The letters agree, the dots do not: set Confirm Parts Placement = Yes before an order. The datasheet labels VDD pin 1.
- Auto-saved as drafts in the JLCPCB account by the upload (two, led-gerbers).

**NextPCB, SK6805-EC20, 2 assembled of 5 boards (2026-12-01, live calculator, not in the cart, no order):** boards 85.59 (5) + parts 58.55 + SMT 341.74 list (setup 75, material 50, assembly 149.47, operation 67.27) = **485.88 list, 285.88 after the 200 promo, before shipping**, 14-27 working days. 5/6 lines matched; F1 0001.2511.PT pending (they price by hand); J1 in (7-18 days), pixel 4-7 days. Files: fab/ led-gerbers.zip, led-bom-nextpcb.xlsx, led-cpl-nextpcb.xlsx. Read back: 2 layers, 160 x 264.9, TG150(Random), 1.6, black, white, 1 oz, 6/6 mil, 0.3 mm, tented, ENIG 1 u", double-sided, PCBA qty 2. The parts table still showed plan qty 1545 pixels (5 sets) after the quantity was set to 2, but 58.55 only adds up at 2 sets (5 sets would be about 136). ⚠️ Confirm in the firm quote. Options entered by hand (Gerber analysis was still running). Form default left: depanelization yes.

**NextPCB LED items are stale and are now an unpaid order (read 2026-12-01, not touched):** NX-board1, NX-asm1 and NX-asm1 are no longer in the cart. They are in order group **order-2**, "Awaiting Payment", created 2026-12-01 13:51:45 their time, total **859.45** (boards 78.75, parts 448.29, assembly 269.50; the remaining 62.91 was not itemised on the page read). Draft 3 files, quoted before SK6805 and 6/6 mil. Who submitted it isn't known; this session didn't. Do not pay it. Cancelling it is not done.

**NextPCB cart, LED md5 2772da75, 5 boards, 5 assembled (2026-12-01 15:21 their time; no checkout, no payment):** **NX-board4** (boards 85.59, 4 days), **NX-asm3** (assembly 469.50 list, 269.50 after the 200 promo: setup 75, material 50, assembly 237.58, operation 106.92; 3-5 days), **NX-asm3** (parts 142.19, 18 days in the cart). **697.28 list, 497.28 promo, before shipping**, 14-27 working days in the calculator. 6/6 lines matched, none pending: F1 0680H5000-05 1.00023 each and J1 7-18 days, pixel 4-7 days. All three "Waiting for Payment": no review seen. Their parser failed on led-gerbers.zip again, so the options were set by hand (hole density and test points read 0).
- Read back from the cart: 2 layers, 160 x 264.9, 5 pcs, single piece, TG150, 1.6, black, white, 1 oz, 6/6 mil, 0.3 mm, tented, ENIG 1 u", IPC 2, cross-outs accepted, no rails; turnkey, double-sided, board breakout yes. "Data conflicts: ask" set in the form, not listed in the detail page.
- Special requests stored on both items and read back. Boards: 0.20 mm min, NPTH holes and 0.25 mm to copper to confirm, mask webs, rails if needed, 3 fiducials. Assembly: rotations, silk dot = VDD, reflow <= 240 C, 72 h / bake 60 C 24 h, F1 front SMD, J1 back after reflow with pixels 1 and 41 shielded, no substitutes. The form says their engineer reviews assembly requests and replies by email.
- ⚠️ The reflow, bake and iron limits come from the Inolux sheet (old pixel), not read in the SK6805 sheet. The bullets at the top of this file still describe the old Schurter fuse on the back; they were not put on the item. Old order group order-2 not touched.

**Checked 2026-12-01:** OPSCO SK6805-EC20 sheet: solder-heat test 260 C, 10 s, 3 times; storage/bake limits and MSL not stated, so the 240 C / 72 h / bake line above stays as the conservative choice (Inolux figures, not confirmed for OPSCO).


**Superseded:** any line above that puts F1 (Schurter 0001.2511) on the back, or lists its lead bend, or lists it as pending. Since 2026-12-01 F1 is the Bel SMD on the front. `fab-sk6805/` (JLCPCB) leaves J1 and F1 out on purpose: **a board from that set has no LED ground until F1 is fitted.**

**PCBWay cart read 2026-12-01 (about 16:20 UTC):** LED PW-asm12: assembly 304.29 + components 84.43 = 388.72 for 2 (before: 478.50 without parts), still "Being reviewed"; BMS PW-asm10 assembly 163.05, components 0.00, "Being reviewed"; both show "Estimated Finish Time 2026-12-07" (meaning unknown). Per-part stock or lead time is not shown ("Quoted BOM: File not upload").

**JLCPCB cart (2026-12-01, no checkout, no payment): led-gerbers-cart_Y7 = Y7-9405566A (boards 47.50) + SMT026120164901-9405566A (assembly 225.28) = 272.78 USD**, 5 made and 5 assembled, both sides, J1 on the bottom, F1 left out. Setup 51.50, stencil 8.27, parts 121.91 (5 items), feeders 6.20, SMT 15.91, placement confirmation 0.45, hand solder 3.61, manual 0.33, fixture 16.54, packing 0.56. PCB 3 days + assembly 4-5 days, 2.60 kg. Shipping for the whole cart: see bms/hw/fab-notes.md.
- J1 C234187: 5 for 5 sets accepted, 5.24 (39 in stock when last read). It is also the part for the BMS J205, so 10 in all. Pixels 1549 pcs 106.88, 100 nF 1557 (3 lines), 22 uF 10, R1 15. Only J1 comes from a scratch CPL row (bottom, 180).
- Viewer: J1's mating side faces the board edge, as it should; drawn about half a pitch and 4 mm off because their origin is the pad centre and ours pin 1 (the holes decide where it goes). Pixels (LED1-LED6, LED22-41 region) read again: letters right, their dot opposite ours, as before.
- Read back: 2 layers, 170 x 264.88 with rails, TG135, 1.6, black, white, ENIG 1 u", tented, 1 oz, 0.3 mm, no Kelvin, no mark; Standard, both sides, Confirm Parts Placement Yes (do not confirm automatically ticked, not shown in the read-back), no bake. Paste default High temp. on the BMS read-back; the LED line was cut off in my read. **No remark was entered: the 240 C reflow limit, the bake and "shield pixels 1, 41" are not on the item.** Customs description "DIY - HS Code 902300".
- Traps: the quote form keeps BMS settings (TG155, 0.2 mm via) after a page change, and then kept a 19.52 Kelvin charge at 0.3 mm. Open the form with a fresh URL.


**Colour (Chris, 2026-12-01): "I want all PCBs black, and flex can be usual orange flex colour."** BMS and LED: black solder mask, white silk, on every quote and order. Flex: the usual orange polyimide / yellow coverlay is fine. Read it back before any order.


**LED board without air holes, live 2026-12-01 (led.kicad_pcb md5 0b76eeb051491e7144f552343a89748d, REV B silk; daa71b78 was the reviewed copper):** pixels, J1, F1, data chain parts and outline unchanged (the three fiducials and nine GND vias near the rods moved; **corrected after review:** 26 data nets were also re-routed, 3713 to 3662 mm in total, and 83 +5 V vias / 60 bridge tracks were replaced by 46 / 35). Rod ends (y ±72, z 51.3 and 142.3): no B.Cu copper within 7.05 mm, no via centre within 7.3 (new gate `led_rods.py`; planted via and track caught). Black mask, white silk in the board file. Gates OK; drop 25 / 2 mV at 2.0 A modelled (33 / 3 with holes; independent review 25.7 / 3.5 mV, 35.7 / 4.8 mV at 2.78 A). `fab/` and `fab-sk6805/` regenerated. **Independently reviewed 2026-12-01: 0 blocker, 0 major; DRC all severities clean except the J1 library note. Silk is REV B since then (the perforated board was REV A). One pad-less 24.5 mm2 +5 V patch at y -79..-72, z 47..54 is removed on purpose: joining it needs a B.Cu bridge next to the rod keep-out. Every cart with the perforated LED (PCBWay, NextPCB, JLCPCB) is stale.**

**PCBWay, REV B no holes, assembled x5 (2026-12-01, cart, under review, no order):** PW-board15 + PW-asm16. Boards 112.22 + assembly 502.33 - 6.15 member + DHL 40.28 - 30.00 = **618.68, parts NOT included**. Finish estimate: boards 5 Dec, assembly 7 Dec. Read back: 160 x 264.9, black, white, TG150, ENIG 1 u", 6 unique / 622 SMD / 1 THT, both sides. The uploaded BOM has **SK6805-EC20**. Superseded: AS1P11/PW-asm12. NextPCB unpaid groups order-3 (551.21) and order-2 (859.45) are old files: don't pay. ⚠️ The silk text inside the Gerbers wasn't checked by the uploader; the board file says REV B.

PCBWay CS ([PCBWay quote contact]) 2026-12-02 02:49 UTC on PW-board15: order notes ignored, built "as designed in the gerber file". Gerbers carry black mask (set on the form too), webs (min 0.26 mm, F1.1-J1.4; others >= 0.38) and NPTH clearance, so nothing is lost. No reply sent.

**PCBWay BOM quotation for the OLD item PW-asm12 (perforated board, 2 assembled; 2026-12-02 04:06 UTC, not answered):** parts 84.43 for 2 sets (SK6805-EC20 0.111 each, 309 × 100 nF 0.006, J1 3.025 at 7-10 workdays), assembly 304.29, PCB 112.22, 1 % member off: **496.77 for 2**. Their one question: the old Schurter 0001.2511.PT THT fuse is out of stock, which the no-hole REV B (Bel 0680H5000-05 SMD) no longer uses. No reply needed for the old item; REV B (PW-asm16) is still in review.

**NextPCB, REV B assembled x5 (2026-12-02, cart NX-board7 / T-NX-asm5 / B-NX-asm5, no order):** boards 85.59 + parts 148.59 + assembly 269.50 after promo = **503.68**, 14-27 working days; SK6805 4-7 days, F1 and J1 7-18. Gerber parse failed; options entered by hand and read back black/white.

**⚠️ SUPERSEDED, don't pay (2026-12-03, adversarial DFM fixes): NX-board11 / NX-asm7 hold page-origin files from before the fixes; re-upload the current fab/ set (lower-left origin) with the order notes above.** NextPCB, REV B, 5 boards, 2 assembled (2026-12-03, cart NX-board11 / T-NX-asm7 / B-NX-asm7, not ordered): boards 85.59 + parts 65.34 + assembly 341.74 - 200 promo = 292.67; 14-27 working days; F1 and J1 7-18, pixels 4-7. Read back black/white.

**PCBWay 2026-12-03:** LED PW-asm16 (5 assembled) quoted, lead 22-25 days (parts sheet in the mail, not opened). Old BMS PW-asm8 "Passed Review" (superseded, payable: do not pay). Current BMS PW-asm14 still in review ([PCBWay sponsor contact] waits on it).

**PCBWay 2026-12-03 10:12 UTC:** LED PW-asm16 (5 assembled, pre-audit files) "Passed Review", payable. Reference only: the LED goes to NextPCB; do not pay this item (its silk and origin predate the overnight fixes).

**NextPCB 2-pc quote, 2026-12-03 15:47 UTC (automated sender; no reply per Chris):** BMS 2 pcs $746.10, LED 2 pcs $492.67, both 14-27 working days; mentions part substitutions to confirm (PI/BOM xlsx attached in Gmail). For the pre-audit files: reference pricing only; the re-upload with the checked files gets its own quote.

**NextPCB re-upload, checked files (2026-12-03 ~21:28 UTC = 12-04 05:28 their time; cart only, no checkout, no payment, no message).** Files: led-gerbers.zip (md5 70905700, board b6aedb2c, board-corner origin), led-cpl-nextpcb.xlsx, led-bom-nextpcb.xlsx. **5 boards, 2 assembled.** Their parser **still failed** on the corner-origin zip ("File parsing failed"), so the origin was not the cause; options entered by hand.
- Items: **NX-board13** (boards 88.43, 4 days), **NX-asm9** (assembly 2 pcs, 341.74 list / 141.74 after the 200 promo, 3-5 days), **NX-asm9** (parts 65.34, 18 days). All "Waiting for Payment" (no review step).
- Calculator: 88.43 + 65.34 + 341.74 (setup 75, material 50, assembly 149.47, operation 67.27) = **495.51 list, 295.51 after promo, before shipping; 14-27 working days.** 6/6 lines matched: F1 0680H5000-05 1.21 and J1 0039300040 1.76 at 7-18 days, SK6805-EC20 0.07485 4-7 days, plan qty 2 sets (618 pixels).
- Read back from the saved item: 2 layers, 170 x 264.9 panel (160 + 5 mm rails left & right, panel by NextPCB 1x1), 5 pcs, TG150, 1.6, **black / white**, 1 oz, 6/6 mil, 0.3 mm, tented, ENIG 1 u", data conflicts "Ask". Assembly: double-sided, PCBA 2.
- Special requests stored: board (rails on the 264.9 edges, NPTH sizes and 0.25 mm to copper to confirm, one origin) and assembly (no substitutes, silk dot = VDD, reflow <= 240 C, 72 h / bake 60 C 24 h, J1 hand-soldered last with LED1/LED41/F1 shielded, rotations).
- **Superseded, don't pay:** NX-board11/NX-asm7/B-NX-asm7 and all older LED items.


## REV C NextPCB upload (2026-12-04 PT; NextPCB time 12-05 07:42; cart only, no checkout, no payment, no message)
**NX-board13/NX-asm9 (and B-NX-asm9) superseded, don't pay**, like every older LED item. In the cart the NX-board13 group's checkbox was seen ticked (not touched).
Files from `../revc/fab/` at 48be3122: led-gerbers.zip (md5 d71b463e), led-bom-nextpcb.xlsx (3e345c12), led-cpl-nextpcb.xlsx (1d18e28d). Their Gerber parser **worked** this time (4 layers, 160 x 264.9).

| Item | What | USD | Build | Status |
|---|---|---|---|---|
| **NX-board17** | boards, 5 | 129.68 | 4 days | Waiting for Payment |
| **NX-asm12** | assembly, 2 | 356.67 list, 156.67 after 200 promo (setup 50, material 20, assembly 197.70, operation 88.97) | 3-5 days | Waiting for Payment |
| **NX-asm12** | parts, 2 sets | 105.88 | 7 days | Waiting for Payment |
| **Total** | calculator | **592.23 list, 392.23 promo, before shipping** | 11-16 working days | |

- Board read back: FR-4, 4 layers, 170 x 264.9 panel (1x1 by NextPCB, rails left & right 5 mm), 5 pcs, TG150, 1.6 mm, black / white, outer 1 oz, inner 0.5 oz, 6/6 mil, 0.3 mm, tented, ENIG 1 u", hole density 1867, test points 3727, stack-up "No Requirement" (layer order is in the remark), cross-outs accept, 100 % FPT, IPC 2. "Data conflicts: Ask" set in the form, not listed on the detail page. DHL to Canada estimate on the bare-board form: 30.39 (before rails).
- Assembly read back: turnkey, **top side**, 2 pcs, board breakout yes, no coating, no FCT, IPC 2, regular cleaning.
- Parts 4/4 matched: SK6805-EC20 0.07485, 1245 pcs, 4-7 days; GRM31CZ71C226ME15L 0.48486, 9, 4-7 days; CC0603KRX7R8BB104 0.00612, 1266, in stock; RC1206FR-07820RL 0.00576, 100, in stock.
- Board remark stored (read back): "LED REV C. NPTH: 4 x 3.4 mm and 1 x 3.0 mm (J1 peg); NPTH-to-copper 0.25 mm: please confirm. Add 5 mm breakaway rails on both 264.9 mm edges (0603 pads are 0.96 mm from them), mouse-bite tabs clear of the edge notches; 3 fiducials are on the board. Gerbers, drills and CPL share one origin: the lower-left board corner. Data conflicts: please ask before any change. 4-layer, 1.6 mm, outer copper 1 oz, inner copper 0.5 oz minimum (heavier is fine). Layer order: Top / In1 (GND plane) / In2 (+5V plane) / Bottom. ENIG, black solder mask, white silkscreen, 6/6 mil, 0.3 mm min drill. No via-in-pad."
- Assembly remark stored (read back): the requested REV C text, unshortened (replaces NX-board13/NX-asm9/NX-asm9, no substitutes, <= 240 C, bake, top only, J1/F1 not assembled, pin 1 = VDD, preview and wait for approval, check LED1/LED22/LED23).
- Cart screenshot: /home/claude/pcb-work/orders/led-revc-cart.jpg.
