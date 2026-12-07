# Per-IC datasheet layout audit (PCB-25), 2026-12-07

Chris asked (PCB-25): "Were manufacturer data sheet placement guidelines followed when routing?"

Reviewer: independent, fresh context (pcb-review skill, checklist §5 "Every IC"). I did not design these boards and wrote nothing to them.

## Scope
- **BMS rev C1** `bms/hw/bms.kicad_pcb` at commit 0521f8e7 (md5 8f4619c8…), the NextPCB ASA16 set.
  - 4 layers, 1 oz: F.Cu / In1 GND / In2 (+BATT, +5V and GND islands) / B.Cu.
- **LED REV C** `led/revc/led.kicad_pcb` at commit c68bef1f (md5 056d331a…).
  - 4 layers: F.Cu / In1 GND / In2 +5V / B.Cu.
- **Method:**
  - every number below was measured with pcbnew (KiCad 10), pad centre to pad centre unless it says otherwise;
  - reference planes were checked with zone fill hit tests at 5 points per track segment;
  - every guideline is quoted from the manufacturer PDF in `bms/design/datasheets/` or `led/design/datasheets/`, extracted with `pdftotext -layout`.
  - Pages are the printed page numbers.
- **Verdicts:**
  - PASS: the board meets the guideline.
  - FAIL: it doesn't meet the guideline as written. The severity of the effect is given separately (failure-modes.md: "Compliance and effect are two answers").
  - N-A: the mechanism the guideline protects against doesn't exist on this board.
  - NOT CHECKED: given with the reason.
- **Layout guides vs criteria:** a datasheet's layout guide is a known-good starting point. Hard requirements ("must", abs max) are treated as criteria.

## Result
**0 BLOCKER, 0 MAJOR, 4 MINOR, 7 NOTE.**
- 64 items judged: 38 PASS, 10 FAIL, 16 N-A.
- 3 items NOT CHECKED (listed at the end).
- Every FAIL is a deviation from a recommendation, and its effect is small on this board.
- None of them needs a rev C1 edit before the order. All are rev D backlog items. M1 and M2 are cheap enough to do in C1 if the board is reopened for another reason.

| IC | Part | PASS | FAIL | N-A | Not checked |
|---|---|---|---|---|---|
| U301 | TPS62933DRLR buck | 8 | 0 | 0 | 0 |
| U303 | TLV1117LV33 LDO | 2 | 2 | 0 | 0 |
| U401 | BQ7695204 | 2 | 0 | 4 | 0 |
| U501 | ESP32-S3-WROOM-1U | 6 | 4 | 3 | 1 |
| U601 | USBLC6-2SC6 | 4 | 0 | 0 | 0 |
| U701 | TXU0304 | 2 | 0 | 0 | 0 |
| U801/802/1001/1002/1202 | SN74LV1T34 ×5 | 2 | 0 | 1 | 0 |
| U1201 | TPS259530 eFuse | 6 | 3 | 1 | 0 |
| Discretes (Q401, Q801/2, Q803/Q1003, Q901/2, Q903/4, Q1001/2, Q1101/2, D301/D902, D302/3/D1201, D403 TSD12C, others) | | 0 | 0 | 6 | 1 |
| LED pixels | SK6805-EC20 ×617 | 4 | 1 | 1 | 0 |
| LED F1, J1 | Bel 0680H, Mini-Fit Jr | 2 | 0 | 0 | 1 |

---

## 1. U301 TPS62933DRLR, 5 V buck (TI SLUSEA4D, Aug 2022, §12.1 p.40)
This IC was already reviewed item by item in `reviews/pcb23-c1-buck-review.md` (rows 21–34). I re-measured only what that review didn't state.

| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "Place the inductor, input and output capacitors, and the IC on the same layer." | U301, L301, C301–C303, C305, C306, C308 all F.Cu (measured) | PASS |
| "Place the input and output capacitors as close as possible to the IC." | Input: C301 1.8 mm, C302 4.1, C303 6.9 mm (buck review row 29, N7). Output: C305/C306 4.8 mm from L301, 7.3/9.0 mm from U301 GND; TI Fig 12-2 also puts COUT at the inductor | PASS (NOTE N1) |
| "VIN and GND traces must be as wide as possible and provide sufficient vias" | 3 GND vias beside pin 4, 1 in the pin-1 island after review fix M1 (buck review, re-review table) | PASS |
| "Place a 0.1-µF ceramic decoupling capacitor … as close as possible to VIN and GND pins" | C301 100 nF, loop ≈ 1.8 × 0.8 mm (row 29) | PASS |
| "Keep the SW trace as physically short and wide as practical" | row 30 | PASS |
| "Place a BST capacitor and resistor close to the BST pin … > 10-mil width" | 0.28 mm (row 31) | PASS |
| "Place the feedback divider as close as possible to the FB pin … separate VOUT trace … away from … switching trace … ground shield" | row 32, N4; In1 GND under. FB track 0.2 mm < 10 mil, which TI asks for "heat dissipation" only (N6) | PASS |
| "Place the SS capacitor and RT resistor close to the IC" | row 33; C307 SS 3.2 mm | PASS |

Coverage: the buck review covers every §12.1 bullet except "same layer" and the output-cap half of "input and output capacitors", which are added above. TI's "2-layer board with 2-oz copper" is a recommendation for thermal resistance; the buck review's M1 recorded the thermal limit (B38).

## 2. U303 TLV1117LV33DCYR, 3.3 V LDO (TI SBVS160C, Jan 2023, §8.5.1 p.14)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "Place input and output capacitors as close to the device pins as possible." | C310 (1 µF, in) 2.95 mm from pin 3; C311 (22 µF, out) 3.17 mm from the pin-2 tab | PASS |
| "separate ground planes for VIN and VOUT … connected only at the GND pin" (for PSRR, noise, transient) | One In1 GND plane for both | FAIL (NOTE N2) |
| "the ground connection for the output capacitor must be connected directly to the GND pin of the device" | C311.2 is 9.47 mm from U303.1. They connect only through vias (1.35 mm and 1.45 mm away) and the In1 plane; there's no direct trace | FAIL (MINOR m1) |
| §8.5.1.2: "area … free of other components … heavier copper … plated through-holes to heat-dissipating layers" | Tab on a F.Cu +3V3 pour, **0 vias** within 3 mm of the tab; reg-3v3.md T_J 113 °C at 0.85 W uses JEDEC 62.9 °C/W | PASS on area, no vias (NOTE N3) |

## 3. U401 BQ7695204, AFE (TI SLUSE13B, Nov 2021, §18.1 pp.75–76)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "The quality of the Kelvin connections at the sense resistor is critical." | SRP (pin 18) and SRN (pin 20) are on GND; current is measured by the Tesla shunt (bq76952.md, D3) | N-A |
| "100-Ω resistors … to the SRP and SRN … 0.1-μF filter capacitor … placed as close as possible to the device" | No SRP/SRN filter (pins grounded) | N-A |
| "A ground plane can also be included around the filter network" | No filter | N-A |
| "REG18 … decoupling capacitor … as close to the REG18 pin as possible, with minimized trace inductance" | C408 (4.7 µF) 2.59 mm, one 0.2 mm × 2.59 mm track | PASS |
| "… connected to a ground plane electrically connected to VSS" | C408.2 has a GND via 1.17 mm away to the In1 plane; VSS pins 17/38/41 are on GND | PASS |
| "adding a Zener diode and series resistor on each [I2C] pin provides more robust ESD performance" | The pins run as SPI to the ESP32, on the board only, with no external exposure. Series R R508–R510/R513 sit at the ESP32 end; no Zeners | N-A (NOTE N4) |

The datasheet asks for no placement of the cell-input RC filters (C401–C405 at 8–15 mm) or the TS 1 nF caps. Only the SRP/SRN filter has a "close to the device" rule, so those caps are not judged against it.

## 4. U501 ESP32-S3-WROOM-1U-N8
Sources:
- module datasheet **v1.8** ("DS"), §9 p.41, §11 p.45;
- Espressif *ESP32-S3 Hardware Design Guidelines*, latest revision **v1.9** ("HDG"), §1.3.x pp.14–18 and §1.4.7–1.4.8 pp.28–30.

| Guideline (quoted) | Source | Board | Verdict |
|---|---|---|---|
| Antenna keep-out: "place the module's on-board PCB antenna outside the base board" | HDG §1.4.7 p.28; DS §3.1 p.10: "WROOM-1U … has no antenna keepout zone" | -1U has a U.FL connector, not a PCB antenna | N-A |
| "A clearance of at least 15 mm is recommended in all directions" (housing) | HDG §1.4.7 p.29 | Applies to the PCB antenna. The external antenna's position in the enclosure is mechanical | N-A (antenna/cable route NOT CHECKED, main-battery) |
| Land pattern with "Via for thermal pad" | DS §11.1 Fig 11-2 p.45 | EP pin 41: 12 PTH GND vias (0.6 mm) in the footprint | PASS |
| "Soldering the EPAD … is not a must … Too much soldering paste may increase the gap" | DS §9 p.41 | EP has **no F.Paste**, so it isn't soldered; all 40 pins pasted | PASS |
| "RC delay circuit at the EN pin … R = 10 kΩ and C = 1 µF" | DS §9 p.41 | C503 1 µF at 5.24 mm from pin 3 (no distance asked) | PASS |
| "add a 0.1 μF filter capacitor between ESP pins and ground when using the ADC" | HDG p.18 | IMD/AC_SENSE/NTC ADCs: 100 nF each ✓. LED_IMON (GPIO5): C1206 **10 nF** | FAIL for 1 of 6 (NOTE N5) |
| "ADC1 is recommended for use." | HDG p.18 | All 6 analog inputs on ADC1 (CH0, 4–8) | PASS |
| "Reserve space for resistors and capacitors on the USB traces close to the chip side." | HDG §1.4.8 p.30 | R603/R604 22 Ω at 1.9–2.2 mm from pins 13/14 | PASS |
| "route them in parallel at equal lengths … 90 Ω … ±10%" | HDG §1.4.8 p.30 | D+ 15.4 mm vs D− 21.2 mm (5.8 mm apart). 0.2 mm single tracks, routed separately on F.Cu and B.Cu, not as a coupled pair; no impedance control in fab notes | FAIL (MINOR m2) |
| "minimize via transitions … add a pair of ground return vias at each transition" | HDG §1.4.8 p.30 | 6 signal vias (D+ 2, D− 4). Only 2 have a GND via within 1.5 mm (0.94, 1.25 mm) | FAIL (in m2) |
| "Ensure there is a continuous reference layer … beneath the USB traces" | HDG §1.4.8 p.30 | F.Cu segments: In1 GND under 83 of 125 samples, the rest at via antipads and the J601 edge. B.Cu segments (≈ x 207–212, y 110–115): In2 under is GND 31, **+BATT 11, none 28** of 70 | FAIL (in m2) |
| "Surround the USB traces with ground copper." | HDG §1.4.8 p.30 | F.Cu GND pour around the U601/R603/R604 area | PASS |
| SPI: "add a series resistor … and a capacitor to ground on the SPI_CLK trace" | HDG §1.3.8 p.14 | The section is in the schematic chapter, about flash SPI; the module has its own flash. The BQ SPI has series R at the ESP32 | N-A |

## 5. U601 USBLC6-2SC6, USB ESD (ST DS4260 Rev 7, §2.3 p.6, Fig 17 p.10)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "the track from data lines to I/O pins … must be as short as possible" | J601 → U601: D+ 5.5 mm, no vias. D− 13.1 mm, 2 vias (it crosses under D+). The layout is flow-through (pins 1→6, 3→4), so the clamp sits before the ESP32 | PASS |
| "from VCC to VBUS pin … as short as possible" | VBUS via (212.4, 109.3) to U601.5 ≈ 4 mm. C603 at 2.4 mm | PASS |
| "from GND plane to GND pin … as short as possible" | U601.2 to the nearest GND via 1.91 mm | PASS |
| Fig 17: CBUS on VBUS | C603 10 nF at the pin. The figure is an example, not a rule | PASS |

## 6. U701 TXU0304PWR, shunt SPI level shifter (TI SCES935A, Nov 2021, §12.1 p.25)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "bypass capacitors on the power supply pins … as close to the device as possible. A 0.1 µF capacitor is recommended" | C701 (3V3) and C702 (5V), both 100 nF, at 1.96 mm | PASS |
| "fast edges into light loads so routing and load conditions should be considered to prevent ringing" | All 4 B-side lines leave through series R703–R706 at the IC | PASS |

## 7. U801, U802, U1001, U1002, U1202 SN74LV1T34DBVR (TI SCLS743E, Feb 2024, §9.1–9.2.1 p.13)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "bypass capacitor should be installed as close to the power terminal as possible … 0.1-μF" | C801, C802, C1001, C1002, C1205: 100 nF at 1.69–2.28 mm from pin 5 | PASS |
| "Each VCC terminal should have a good bypass capacitor" | One per IC | PASS |
| "unused inputs … must not be left unconnected" | Single buffer, 1 input, used | N-A |

## 8. U1201 TPS259530DSGR, LED 5 V eFuse (TI SLVSE57C, Apr 2018, §11.1 p.34)
| Guideline (quoted) | Board | Verdict |
|---|---|---|
| "a ceramic decoupling capacitor of 0.01 µF or greater … between the IN terminal and GND" | C1201 100 nF + C1202 22 µF | PASS |
| "minimize the loop area formed by the bypass-capacitor connection, the IN terminal, and the GND terminal" | C1201.1 is 2.3 mm from IN pins 3/4. C1201.2 reaches EP/GND through the F.Cu pour, ≈ 3 mm. Loop ≈ 4–5 mm² | PASS |
| "High current-carrying power-path connections … sized to carry at least twice the full-load current" | Full load is 2 A (LED 10 W cap), so 2× = 4 A; ILIM ≈ 2.6 A (787 Ω, Table 7.5 scaling). OUT: 0.3 mm × 0.7 mm neck at pin 5 (limited by the pad), then **0.8 mm F.Cu for ≈ 9 mm** to C1204/D1201, then 3.0 mm B.Cu. IN: 0.6 mm F.Cu stubs, 1.7 mm and 0.8 mm long. IPC-2221 external 1 oz, 0.8 mm: ≈ 10 °C at 2 A, ≈ 47 °C at 4 A | FAIL at 2× (MINOR m3) |
| "The GND terminal must be tied to the PCB ground plane at the terminal of the IC." | EP and pin 8 sit in the F.Cu GND pour, with GND vias 1.8 and 1.9 mm from the EP centre and In1 GND under. No vias inside the EP | PASS |
| "Locate … RILM … close to their connection pins" | R1201 (787 Ω) 1.78 mm from pin 7 | PASS |
| "… CdVdT … close" | C1203 2.66 mm; one 2.2 mm track | PASS |
| "Connect the other end of the component to the GND pin of the device with shortest trace length." | R1201.2 is 2.29 mm from pin 8 and C1203.2 is 4.57 mm. Both reach it through the pour/via and the plane, not a trace | FAIL (NOTE N6) |
| "Resistors for the EN/UVLO … pin" close | EN is driven directly by GPIO45 (R502 is the strap pull-down at the ESP32); there's no UVLO divider | N-A |
| "a protection Schottky diode … must be physically close to the OUT pins" | D1201 (SS14) is 7.36 mm from pin 5. C1204 22 µF sits between them at 3.9 mm | FAIL (MINOR m4) |
| RILM/CdVdT "traces must not have any coupling to switching signals" | ILM net 7.5 mm (F.Cu + B.Cu, 2 vias) to R1205. No SW node within the area (the buck is at x ≈ 237) | PASS |

## 9. Discretes
I checked each datasheet for layout text: `grep layout|close to|place` on the extracted text.
- **No layout guidance beyond a land pattern:** BSZ146N10LS5 (Q801/Q802), SI2319DDS, BSS138, MMBT3904, DMN61D8L, FCX491A ("Suggested Pad Layout" only), SMAJ15A ("Mounting Pad Layout"), SS14, BAS116, BAT54S, MMSZ5248B, SRP5030TA. → 6 rows N-A (FETs, BJTs, TVS, Schottky, small-signal diodes, inductor).
- **TSD12C D403** (TI SLVSH42C, Oct 2024, §6.1 p.13): no layout section. It refers to TI's "ESD Packaging and Layout Guide", which I didn't read. → NOT CHECKED.

## 10. LED REV C: SK6805-EC20 (OPSCO spec SPC/SK68XX-EC20 Rev A2, §6 p.5, §16 p.9)
Covers LED* (all 617 pixels: same footprint, same cap pattern). I sampled LED1, LED22, LED23, LED360 and LED579 by hand; the cap check below covers all 617 pixels.

| Guideline (quoted, translated) | Board | Verdict |
|---|---|---|
| §16: "a decoupling capacitor between each LED is indispensable" (各灯珠间的退偶电容则必不可少) | 617 × 100 nF, one per pixel. All 617 within 3.2 mm of their own VDD pin (582 ≤ 2 mm). Samples: C1, C22, C23, C360, C579 at 1.4–2.6 mm | PASS |
| §6 "PCB recommended pad size": 0.8 × 0.7 mm pads, 0.5 mm gaps | Footprint pads 0.8 × 0.7 at ±0.65 / ±0.6 mm (gaps 0.5 / 0.5). Pin order is the datasheet top view rotated 180°, the same cyclic order | PASS |
| §5 pinout 1 VDD, 2 DOUT, 3 GND, 4 DIN | LED1, 22, 23, 360, 579: pad 1 +5V, 2 DOUT → next DIN, 3 GND, 4 DIN | PASS |
| §16 app 1: "series protection resistor at the signal input and output, R1 ≈ 500 Ω", to stop hot-plug damage during test | Board input: R1 820 Ω between J1.2 and the LED1 DIN trace | PASS |
| (same) between pixels | No R between pixels. The longest pixel-to-pixel run is 30.7 mm (median 7.1 mm); the last DOUT (LED617) is an unconnected pad | FAIL as written; N-A by mechanism: on-board links can't be hot-plugged (NOTE N7) |
| §16 app 2: long runs need series R "at both ends", value by test | Only the input run is long: /D1 is 157 mm from R1 to LED1. The 820 Ω at the source, with ≈ 20–25 pF of trace, gives τ ≈ 20 ns ≪ 300 ns T0H | N-A (on-board, one source R is enough) |

## 11. LED REV C: F1 and J1
| Guideline | Board | Verdict |
|---|---|---|
| Bel 0680H: ratings tested on "1 oz. copper, 5mm wide" trace (500 mA–5 A) | F1 (5 A) is between the B.Cu /GND_IN zone (6.7 × 6.2 mm, 24 mm²) and the B.Cu GND plane | PASS |
| J1 Mini-Fit Jr: datasheet gives a hole pattern only | +5V pin straight into the In2 +5V plane; GND_IN through F1 | PASS |
| Molex PCB layout (PS doc) hole/keep-out dims vs footprint | Not in scope (footprint, checked at release) | NOT CHECKED |

---

## Findings

### MINOR
- **m1. U303: C311's ground doesn't go straight to the LDO GND pin.**
  - Where: C311.2 (264.1, 151.07) and U303.1 (255.25, 147.7), 9.47 mm apart.
  - Rule: SBVS160C §8.5.1 p.14: the output cap's ground "must be connected directly to the GND pin".
  - Effect: the return runs via → In1 → via (≈ 1–2 nH). That degrades PSRR and transient response a little. The LDO stays stable: its stability needs COUT ESR/value, not the route.
  - Fix: a ≥ 0.5 mm F.Cu GND trace from C311.2 to U303.1 if the area is clear, or move C311 to the pin-1 side.
  - Cost: rev D backlog. In C1 only if the board is reopened.
- **m2. USB D+/D− not routed as a 90 Ω pair; vias without return vias; part of the B.Cu run over +BATT and a plane gap.**
  - Where: U601/R603/R604 area, x 207–213, y 106–117.
  - Rule: HDG §1.4.8 p.30.
  - Effect: the ESP32-S3 USB is full speed (12 Mb/s, 4–20 ns edges). The whole run is 15–21 mm, electrically short, and the 5.8 mm skew is ≈ 35 ps. Signal integrity is not at risk. Crossing the In2 +BATT/void region slightly raises emission and ESD coupling.
  - Fix: route D+/D− as a coupled pair on F.Cu over In1 GND (0.2 mm / 0.15 mm gap is close enough at FS). Keep D− on F.Cu by swapping the U601 orientation, or accept one crossing with 2 GND stitch vias. Add a GND via next to each remaining signal via.
  - Cost: rev D. Not worth a C1 re-spin.
- **m3. eFuse power path is sized for 1×, not 2×, full load.**
  - Where: /LED_5V_SW 0.8 mm F.Cu from U1201.5 to C1204/D1201 (≈ 9 mm); +5V 0.6 mm stubs at pins 3/4.
  - Rule: SLVSE57C §11.1 p.34, "at least twice the full-load current".
  - Effect: at the real 2 A, ≈ 10 °C rise (IPC-2221). At 4 A, ≈ 47 °C, but ILIM (≈ 2.6 A) never lets 4 A flow for long.
  - Fix: widen the F.Cu run to ≥ 1.5 mm (≈ 17 °C at 4 A) where the area allows, or parallel it on B.Cu with 2–3 vias.
  - Cost: rev D. In C1 only if reopened.
- **m4. D1201 (OUT Schottky) is 7.4 mm from the OUT pin.**
  - Rule: SLVSE57C §11.1, "must be physically close to the OUT pins".
  - Effect: the diode clamps negative swings when the LED harness inductance discharges at turn-off. C1204 (22 µF) at 3.9 mm absorbs that energy first: 160 mm of cable ≈ 0.15 µH at 2.6 A is ≈ 0.5 µJ, so the cap dips ≪ 1 V and doesn't go negative. Real risk is low.
  - Fix: swap the positions of D1201 and C1204, or place D1201 at pin 5.
  - Cost: rev D.

### NOTE
- **N1.** Buck output caps sit at the inductor, 7–9 mm from U301 GND. That is TI's own Fig 12-2 arrangement; the output current is continuous. Nothing to do.
- **N2.** TLV1117LV: one shared GND plane, not split VIN/VOUT grounds. TI offers the split as an AC-performance improvement, and on a mixed-signal 4-layer board one solid plane is the better choice. Nothing to do.
- **N3.** U303 tab has no thermal vias. T_J 113 °C was computed at 0.85 W with JEDEC θJA; the real 3V3 load (ESP32 average ≈ 0.1–0.15 A, so ≈ 0.25 W) is far below that. Rev D: add +3V3 copper on B.Cu under the tab with 4–6 vias. In2 is +BATT there, so the vias can only reach B.Cu.
- **N4.** BQ76952 I2C Zeners: N-A, the pins are on-board SPI.
- **N5.** LED_IMON ADC filter is 10 nF, not the recommended 0.1 µF. The designer chose it for τ ≈ 1 ms with R1205 100 kΩ (pcb23-ilm-review). Charge sharing with the ≈ pF sample cap is < 0.1 %. Nothing to do; record in decisions.md if not already there.
- **N6.** RILM and CdVdT ground ends return through the pour and plane, not by trace to pin 8. The ILM loop carries µA and CdVdT is a ms-scale ramp. Nothing to do.
- **N7.** SK6805: no series R between pixels. The datasheet's reason (hot-plug during test) doesn't apply on board, and every pixel re-shapes the data. Nothing to do.

## Not checked
1. ESP32 U.FL antenna and cable route inside the enclosure (HDG §1.4.7 housing clearance): mechanical, main-battery's scope.
2. TSD12C (D403): its datasheet has no layout section and refers to TI's ESD Layout Guide, which I didn't read.
3. Molex Mini-Fit Jr J1 footprint against the Molex PCB layout drawing: footprint scope, not datasheet placement.

Not re-done here, because it was covered elsewhere:
- buck pin, footprint and thermal (`reviews/pcb23-c1-buck-review.md`);
- decoupling distances for every cap (`reviews/decap-sweep-2026-12-07.md`, whose numbers I reproduced for the caps I sampled).
