# Front LED board fab notes (draft, not released)

- 2 layers, FR-4 1.6 mm, 1 oz, black mask both sides ⚠️ (mask colour follows the BMS default), silk: white, capacitor outlines on the front, text on the back, ENIG ⚠️ (HASL alternative), min trace/space 0.20/0.20 mm: order **6/6 mil** (the quote form was set to 8/8, 0.203 mm, too tight), NPTH to copper 0.25 mm (confirm with the fab), min drill 0.3, min via 0.6/0.3.
- 267 non-plated Ø6.0 air holes, plain outline, 4 × Ø3.4 and 1 × Ø3.0 (J1 peg) NPTH. 
- PCBA: 309 pixels, 309 × 100 nF, R1, 2 × 22 µF, all on the front, two pixel rotations (0° and 180°): check the first article against the datasheet pin 1 (VDD).
- **Reflow peak ≤ 240 °C**; pixels MSL-sensitive: use within 72 h of opening, bake 60 ± 5 °C 24 h if not (Inolux v1.3 p 10-11).
- Hand-solder after reflow, back side: J1 (Mini-Fit 2×2) and F1 (Schurter 0001.2511.PT, leads bent to 31.1 mm pitch, clipped flush on the front, ≤ 2 mm proud). **Mask pixel 1 and pixel 41 (0.45 and 0.98 mm from J1 joints); iron limits (260 °C, 5 s, Inolux p 12) apply to the pixels only: shield them and solder J1 and F1 normally.**
- Panel: 5 mm rails on both 264.9 mm sides, mouse-bite tabs clear of the notches; 3 fiducials on the board (F.Cu 1 mm, mask 2 mm).
- Not checked by any fab: mask webs at 0.5 mm pads, F1 lead bend, J1 tails into the 3.0 mm diffuser gap.

## NextPCB quote (2026-12-01, calculator plus files, no order)
5 boards 160 × 264.9 mm, 2 layer, black, ENIG 1 µ", 8/8 mil (should have been 6/6; re-quote at 6/6), 0.3 drill, assembled, files led-gerbers.zip (their parser failed to read it; parameters set by hand ⚠️), led-bom-nextpcb.xlsx, led-cpl.xlsx:
PCB 78.75 + BOM 413.98 + SMT 469.50 (269.50 after the 200 promo) = **962.23 list, 762.23 promo**, without shipping. J1 and F1 are pending (manual pricing). Assembly side "double-sided" because J1 and F1 are on the back. Build 65-78 working days, driven by IN-PI20TAT5R5G5B at 58-69 days from their source; other parts in stock.
- **Sponsorship not applied:** the sponsor deal (front board) is with Zep; this is the public calculator.
- **Lead-time fix:** supply the pixels (1545 for 5 boards; a distributor stocked enough on 2026-11-30) or ask NextPCB to; J1 and F1 can be hand-fitted.
In the NextPCB cart since 2026-12-01 09:12 (their time): P-E115379ASA1 (boards), T-E115379AA1 (assembly), B-E115379AA1 (parts); conflicts = ask; **not checked out**. J1 and F1 get priced within about 1 working day.

**Draft 4 (md5 9c3e5c4c, 2026-12-01): the NextPCB cart holds draft 3 files. Re-upload and re-quote at 6/6 mil before any order.** fab/ has led-assembly-front.pdf and -back.pdf.
**NextPCB finished (2026-12-01, draft 3 files, read from the cart, no checkout):** boards 78.75 + assembly 269.50 (469.50 list) + parts 448.29 (whole BOM, 413.98 before J1 and F1; whether both are in the 448.29 was not opened line by line ⚠️) = **796.54 promo, 996.54 list, before shipping.** Parts build time now **18 days** (the calculator had said 65-78 working days). Status: waiting for payment. Draft 4 files and 6/6 mil would need a re-quote before ordering.

**JLCPCB quote, SK6805-EC20 (2026-12-01, signed in, no cart item saved, no order):** 5 boards 160 x 264.88, 2 layers, black, ENIG, Standard PCBA top side, edge rails by JLCPCB, J1 and F1 left out. Boards 47.50 + parts 116.68 (pixels 106.88) + setup 25.75 + stencil 8.27 + feeders 6.20 + SMT 15.91 + packing 0.56 = **220.87 USD before shipping**; boards 3 days, assembly 3-4 days. All 8 BOM lines matched by MPN. Files: `fab-sk6805/` (BOM and CPL in xlsx; designators split under 2048 characters per cell). Pixel C2890036: 2,794 live stock, 2,400 orderable. JLCPCB reflow 255 +-5 C; pixel sheet: 260 C 10 s three times. **Before an order: pixel rotations in their viewer, power and idle current, J1/F1.**
