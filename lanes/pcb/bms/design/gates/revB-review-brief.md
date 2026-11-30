> Superseded 2026-11-30: written before routing. Board is md5 7a54acfe, J210 and U302 are gone; reviews are docs/reviews/chris-review-pass4-layout.md and pass6-interlock.md.

# Rev B layout review: brief (prepared 2026-11-30, before routing)

Run with the pcb-review skill on the routed board, by a fresh reviewer who gets only the artifacts below. Not run yet.

**Artifacts:** `hw/bms.kicad_pcb` (once it is rev B), `hw/render/schematic.pdf`, `design/intent.md`, `design/decisions.md` (B27), `design/parts/`, `spec/interface.md`, `spec/requests/main-battery-bms-revB.md`, fab package.

**State of the unrouted copy:** DRC 0 errors, 0 vias in pads, 286 connections open, 203 of 203 references on silk. Netlist matches the spec, ERC 0 errors, 1 warning (pin_to_pin). Pin table checked against the netlist: no mismatch.

**Re-derive, do not trust:**
1. In2 split (GND left of x 129.5, +BATT right, finger to AFE and J206 at y 9.6-11.7): every net on an adjacent layer crossing the gap needs a return path. Check the 9 AFE buses (y 22.6-26.6) and the 4 SH_* buses (y 43-44.5) over their whole length.
2. Pack current: J203 -> GV14 (5.2 A, 75 ms), LOAD_P to R911 and D902, +5V trunk (B.Cu, 0.8-2 mm), +3V3 trunk, VBUS. Voltage drop and heat, including every via pair.
3. GND exists in J203 only; J210 carries chassis alone. Connector mis-mating (J203 2x3, J205 2x2, J210/J204/J207/J208/J209 2x1).
4. MCU pins against ESP32-S3 datasheet v2.2 Tables 2-1 and 2-2: GPIO15/16 are listed there as XTAL_32K_P/N and glitch low; GPIO18 (BQ_CS) glitches low and high.
5. Outline 213.4 x 65, corner radius 1.5: J203 body to corner, M3 head <= 6.8 mm at x 105, R911 3.4 mm from the bottom edge.
6. TH1301 now at (88, 6.5), R1301/R1302/C1301 near U501: about 35 mm of 10 k-class trace, filtered at the MCU. Check noise pickup.
7. U302, U301, U1201 hot loops and thermal pads against their datasheet layouts; C312 moved 0.5 mm for the U302 label.
8. Looks: empty areas at x 68-100 (top) and x 125-175 (middle), alignment, label legibility.

**Known and accepted:** Mini-Fit top 1.0 mm below the lid; 39 Hz board mode; 148 lib_footprint_issues warnings.

## Return-path audit by pcb (2026-11-30, routed board md5 24a82849)
F.Cu sits over the unbroken In1 GND plane. Only B.Cu nets see the In2 split. B.Cu nets crossing it: +3V3, +5V, VBUS (rails), BQ_DDSG, PRE_EN1, SNS_GV14 (static or slow), BOARD_NTC_ADC, FLEX_NTC4, FLEX_NTC5, U401-PACK, CELL4_TAP, REGIN, Q401-C, VC16 (slow or DC), and USB_CONN_D_N at the +BATT finger (12 Mb/s, about 2 mm over the finger). No SPI, LED data or buck switching node crosses. Judge USB and the 2.1 mm finger.
