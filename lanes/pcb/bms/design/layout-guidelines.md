# Per-IC datasheet layout audit (PCB-25), 2026-12-07

Chris asked (PCB-25): "Were manufacturer data sheet placement guidelines followed when routing?"

Reviewer: independent, fresh context (pcb-review skill, checklist §5 "Every IC"). I did not design these boards and wrote nothing to them.

## Scope
- **BMS rev C1** `bms/hw/bms.kicad_pcb` at commit 0521f8e7 (md5 8f4619c8…), the NextPCB NX-board16 set.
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
- **Section 15 (B3 flex, pcb, 2026-12-07): 13 rows: 7 PASS, 6 OPEN; not independently reviewed yet.**
- **Sections 12–14 (BMS Q/J/F, second reviewer, 2026-12-07): 0 BLOCKER, 0 MAJOR, 0 MINOR, 5 NOTE (N8–N12).** 41 rows: 33 PASS, 2 FAIL as written (Q801/802 test-condition copper, SOT-23 pad width; effect nil for both), 4 N-A (no maker rule), 2 NOT CHECKED (J201 stencil thickness, F201/202 dry fit). No rev C1 edit needed before payment.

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

## 12. BMS FETs/BJTs (Q401, Q801, Q802, Q803, Q901–Q904, Q1001–Q1003, Q1101, Q1102)
Added 2026-12-07 by a second independent reviewer (fresh context; board md5 8f4619c8, unchanged). Sources: `layout-sources-qjf.md`. I re-read every ⚠️ value I rely on from the PDF (rendered page or `pdftotext -layout`). Board numbers measured with pcbnew (KiCad 10). Where the maker gives no land, the footprint is judged against IPC-7351 / the KiCad library footprint the maker's drawing matches, and the row says so.

| Rule (quoted) | Source (doc rev page) | Board measurement | Verdict |
|---|---|---|---|
| **Q801/802** copper land: drain 2×1.145 = 2.29 wide × 1.9 + 0.46 = 2.36 tall; source pad (pins 1–3) and separate gate pad, 0.9 tall, 1.0 below centre; 0.65 pitch | Infineon PG-TSDSON-8 FL footprint drawing, 1 p. (no rev), "copper" | Drain pads 5–8 together 2.39 × 2.46; source pads 1–3 1.74 × 1.00; gate 0.44 × 1.00; each edge +0.05 mm vs the drawing, positions within 0.03 mm | PASS |
| **Q801/802** solder-mask openings (hatched): drain 2.29 × 2.36, source 3 lead openings 0.34 wide, gate 0.34 × 0.9 | same drawing, "solder mask" | Custom mask pads 2.290 × 2.360 (drain) and 1.640 × 0.900 (source, with lead notches); gate mask 0.34 × 0.90: identical. Copper 0.05 mm under mask at each edge | PASS |
| **Q801/802** stencil apertures: 4× 0.24 × 0.6, 2× 0.24 × 1.4, 1.09 × 1.4, 2× 0.668 × 0.35, 3× 0.24 × 0.3 ("0.3 3×"), gate 0.24 × 0.7 | same drawing, "stencil apertures" | F.Paste-only pads: 4× 0.24 × 0.6, 2× 0.24 × 1.4, 1.09 × 1.4, 2× 0.67 × 0.35, 3× 0.24 × 0.3, 0.24 × 0.7. Numbered copper pads carry no paste | PASS |
| **Q801/802** pinout "Drain Pin 5-8, Gate Pin 4, Source Pin 1-3" | BSZ146N10LS5 DS Rev 2.3 p.1 | Q801 S = GV14_MID, G = Net-(D801-K), D = /GV14_X2; Q802 S = GND, G = Net-(Q802-G), D = GV14_MID | PASS |
| **Q801/802** R_thJA 60 K/W is for "Device on 40 mm x 40 mm x 1.5 mm epoxy PCB FR4 with 6 cm2 (one layer, 70 µm thick) copper area for drain connection" | DS Rev 2.3 p.3, Table 3 fn 2 | Q801 drain (/GV14_X2): ≈ 6 mm² pad + 2.0 mm COIL tracks (2 vias 2.5 mm away). Q802 drain (GV14_MID): ≈ 6 mm² pad + 4.2 mm² F.Cu zone + 8.2 mm² track ≈ 0.18 cm², 1 oz. ≈ 3 % of the test condition: the board is the "minimal footprint" row, 62 K/W max | FAIL as written (it is a test condition, not a rule); thermal judged in the next row. NOTE N8 |
| **Q801/802** at the real coil current: T_j max 150 °C (Table 2 p.3); R_DS(on) 20.8 mΩ max at V_GS 4.5 V (Table 4 p.4), × 1.5 hot = 31 mΩ | DS Rev 2.3 pp.3–4; coil current `parts/gv14-driver.md` (5.2 A worst pick-up, 75 ms; 0.23 A hold) | Pick-up: 5.2² × 0.031 = 0.84 W per FET for 75 ms; even with the steady-state 62 K/W, +52 K → T_j ≤ 112 °C at T_A 60 °C ⚠️ (enclosure ambient assumed). Hold: 1.6 mW, +0.1 K. Economizer failed (pick-up current continuous; at 60 °C the coil is +14 %, ≈ 4.0 A): 0.49 W → +30 K self + ≈ 15 K from the other FET 5.4 mm away ⚠️ → ≈ 105 °C | PASS |
| **Q801/802** thermal vias, copper spreading, Kelvin source: no guidance | DS pp.1–11 and footprint drawing (searched) | Q802 source pads sit in the F.Cu GND pour with 6 GND vias to In1 at 1.1–2.5 mm | N-A (no maker rule) |
| **Q801/802** source/gate routing: no maker rule | — | Q801 S to Q802 D through a 3.0 mm wide GV14_MID F.Cu zone, 1.5 mm long. Gates 0.2–0.25 mm, ≈ 10 mm (Q801, via 1 k and D801) and 9.2 mm (Q802), F.Cu. Hard switching only, no PWM (GV14 note 7), so gate-loop inductance has nothing to ring against that matters | N-A (no rule); routing adequate |
| **Q901/902** land: the datasheet's pad page is "Recommended Minimum PADs for PowerPAK 8 x 8L Single" (wrong package); no SOT-23 land in the document | Vishay SI2319DDS 79400 S24-0965 Rev B p.8 | KiCad `SOT-23` (IPC-7351 nominal): 3× 1.475 × 0.60 at 1.875 row pitch, 0.95 lead pitch. Matches onsemi's case-318 land (row below) as a superset | N-A (no maker land; IPC-7351 PASS) |
| **Q901/902** "Maximum under steady state conditions is 175 °C/W"; R_DS(on) 0.100 Ω max at V_GS 4.5 V | 79400 Rev B p.1, note d | Precharge ≤ 1.46 A for ≤ 0.5 s (`intent.md`): 0.21 W → ≤ +37 K even taken as steady state | PASS |
| **Q1001/1002/1101/1102** Suggested Pad Layout SOT23: C 2.0, X 0.8, Y 0.9, Y1 2.9 (X pad width, Y pad length) | Diodes DMN61D8L DS37630 Rev 4-2 p.8 | KiCad `SOT-23`: 0.60 wide × 1.475 long at 1.875 row pitch. Lengthwise it covers the maker's pads (±0.55…±1.45 inside ±0.20…±1.675); it is 0.20 mm narrower | FAIL as written (width); effect nil, NOTE N9 |
| **Q1001/1002/1101/1102** R_θJA 321 °C/W "with minimum recommended pad layout" (Note 5); R_DS(on) 2.4 Ω max at V_GS 3 V | DS37630 Rev 4-2 pp.2–3 | Q1001 and Q1002 are in series and carry the charger-relay coil, 162 mA continuous while charging (`intent.md`): 63 mW, +20 K each. Q1101/Q1102 see latching-relay pulses only | PASS |
| **Q803/1003, Q903/904** "RECOMMENDED MOUNTING FOOTPRINT": 3× 0.56 × 0.95 pads, 2.90 overall, 0.95 pitch | onsemi 98ASB42226B (CASE 318, issue AU, 14 Aug 2024) p.7 of BSS138LT1/D Rev 15. MMBT3904LT1/D Rev 15 cites the same case number; I read the BSS138 copy | 3× 0.60 × 1.475, 3.35 overall, 0.95 pitch: copper is a superset of the maker's pads | PASS |
| **Q803/1003, Q903/904** R_θJA 556 °C/W, P_D 225 mW | BSS138LT1/D and MMBT3904LT1/D Rev 15 p.1 | Q803/Q1003 are sense pull-downs (µA–mA); Q903/Q904 drive the precharge P-FET gates (mA): each ≪ 10 mW | PASS |
| **Q401** Suggested Pad Layout SOT89: C 1.500, X 0.580, X2 1.933, Y 1.730, Y4 4.530 | Diodes FCX491A DS33055 Rev 6-2 p.6 | Pads 1/3 0.580 × 1.730 at 1.500 pitch; tab pad 2 (custom) 1.933 × 4.530. Tab inner shape (X1, Y1–Y3) not compared edge by edge, bounding box equal | PASS |
| **Q401** pinout 1 B, 2 C (tab), 3 E | DS33055 p.1 | pad 1 BREG, pad 2 Net-(Q401-C), pad 3 REGIN | PASS |
| **Q401** R_θJA 125 °C/W "on 15mm X 15mm FR4 PCB with high coverage of single sided 1 oz copper" | DS33055 p.2 Note 5 | ≈ 46 mW (`parts/bq76952.md`) → +6 K, though collector copper is only the tab + 1.1 mm² of track | PASS |

## 13. BMS connectors (J201, J202, J203, J204, J205, J206, J207, J208, J601)

| Rule (quoted) | Source (doc rev page) | Board measurement | Verdict |
|---|---|---|---|
| **J201** land width "0.3±0.03 (Land)", land length 1.3±0.1, A 5.5 (12 contacts) | Hirose FH12 catalog p.10, 0.5 mm bottom contact, Land/Metal Mask table | 12 pads 0.28 × 1.30 at 0.50 pitch, span 5.50 | PASS (0.28 within ±0.03) |
| **J201** mounting tabs: B 11.1, C 7.5, tab 2.2±0.1, 1.5±0.1 from the signal land | same | MP 1.80 × 2.20 at 9.30 centre to centre → outer 11.10, inner 7.50; signal to MP centre 3.25 = 0.65 + 1.5 + 1.1 | PASS |
| **J201** "Fully insert the FPC/FFC parallel to mounting surface, with the exposed conductive traces facing down"; "insert perpendicularly with respect to the connector" | FH12 catalog, bottom contact, Operation 2) and Precautions 5) | FPC enters the −x face; connector front (fab) at x 100.40, board edge 99.95: the tail comes straight and flat from off-board, nothing in between. Flex side: `flex/design.md` R1 "contacts down", tip 0.30 ± 0.05 with PI stiffener ≥ 0.188 (Hirose: FPC 0.3 ± 0.05, "stiffener thickness to 0.188 (7.5mil) min.") | PASS |
| **J201** actuator: "Do not apply force in the direction of arrows A, B, or C while the lock lever is open"; no keep-out given | FH12 catalog, Precautions 3) | Courtyard 100.02–107.97 × 114.42–126.59 holds no other part (DRC courtyard clean) | PASS |
| **J201** "Recommended metal mask thickness : 0.15mm" | FH12 catalog p.10 | Stencil thickness is an order parameter of the PCBA, not in the board file | NOT CHECKED (confirm on the NextPCB stencil line) |
| **J202/203/204/205/206/207/208** circuit holes ".071±.002 (1.80±.05) DIA." | Molex 55690002-SD Rev A2 sheet 1, recommended hole layout | All 30 circuit holes 1.800 | PASS |
| **J202/203/204/205/206/207/208** ".165±.004 (4.20±.10) NON-ACCUM." pitch; rows ".217±.004 (5.50±.10)" | same | 4.200 pitch, 5.500 rows on all | PASS |
| **J202/203/204/205/206/207/208** peg holes ".118±.002 (3.00±.05) DIA." at ".287±.003 (7.30±.08)" from the ckt #1 row | same | 3.000 NPTH, 7.300 from the near row on all seven | PASS |
| **J202/203/205** peg spacing: 6 ckt "B" 8.4, 8 ckt 12.6; 4 ckt one peg ".083±.003 (2.10±.08)" off the ckt column. **J204/207/208** (2 ckt): peg on the ckt column | same | J202 12.600; J203, J206 8.400; J205 2.100; J204, J207, J208 0.000 | PASS |
| **J202/203/204/205/206/207/208** "RECOMMENDED HOLE LAYOUT FOR .070/(1.78) MAX. THICK P.C. BOARD" | same | Board 1.6 mm | PASS |
| **J202/203/204/205/206/207/208** pad size: Molex gives holes only | — (IPC-2221 class 2) | 2.7 × 3.7 oval; J206.5 trimmed to 2.7 × 2.7 for the AC_SENSE clearance (B34a): annular ring ≥ 0.45 mm | PASS |
| **J202/203/204/205/206/207/208** mating plug and finger clearance: no keep-out on the sheet; mated length "23.50 REF", latch on top; mates with 5557 receptacle | same, mating view | Housing fronts (KiCad fab) 0.45 mm inside the board edge on all seven, mating straight off the board (J202–J205 +y edge, J206/J207 −y edge, J208 −x edge): the plug and its latch are fully off-board and the latch is pressed from above. Tightest pair J203–J205: housings 1.2 mm apart | PASS; NOTE N11 |
| **J202/203/204/205/206/207/208** "10) PARTS ARE NOT DESIGNED FOR CURRENT SHARING." | same, note 10 | J205 GND on pins 3 + 4 in parallel, but either pin alone carries the full 2.8 A LED current; J204 coil 5.2 A pulse on one pin; nothing relies on sharing | PASS |
| **J202/203/204/205/206/207/208** "9) CONNECTORS ARE NOT TO BE MATED AND UNMATED WHILE CIRCUITS ARE LIVE." | same, note 9 | J203.2/.4, J204.1 and J206.1 are B+ whenever the pack is connected. `bringup.md`: "Do not plug or unplug any connector live." J208 is the exception (24 Dec): pin 1 is TS2 through R418 1 k, ≈ 5 V behind 4.6 MΩ asleep, 3.3 V behind 100 k awake; no arc possible | PASS on the board; procedure item, NOTE N12 |
| **J601** "8x 0.30", "4x 0.60" pads, "12x 1.15" long, 0.50 pitch, "Tolerance: ±0.05mm" | GCT USB4105 drawing B4 (rev 18/12/23) sheet 1, Recommended PCB Layout | 0.28 / 0.58 × 1.15, 0.50 pitch | PASS (−0.02 within ±0.05) |
| **J601** shell slots: upper "2x 1.70" slot in "2x 2.10" pad, lower "2x 1.40" in "2x 1.80", "4x 0.60" slot width, "4x 1.00" pad width, 8.64 across | same | Upper 0.60 × 1.70 drill in 1.00 × 2.10; lower 0.60 × 1.40 in 1.00 × 1.80; 8.64 across | PASS |
| **J601** "2x Ø0.65" holes at 5.78; lower slot to peg "3.68", to the signal land "4.18" | same | 0.65 NPTH at 5.78; 3.68; 4.18 (to the land's inner edge, which is the upper-slot centre line) | PASS |
| **J601** "PCB Edge" at the shell front (front to lower tab 2.60); plug overmold "1.85 Min" | same, layout and Plug and Receptacle Mating View | Shell front ≈ 0.55 mm inside the board edge (lower slot 3.20 mm from the edge): overmold to board-edge clearance ≈ 1.3 mm ⚠️ (my reading of the 1.85 Min dimension) | PASS; NOTE N10 |

## 14. BMS fuse clips (F201, F202)

| Rule (quoted) | Source (doc rev page) | Board measurement | Verdict |
|---|---|---|---|
| **F201/202** 3517 mounting detail: four holes ".067 [1.70] DIA." | Keystone catalog 75 p.54, "Fuse Clip Layout & Mounting Details" | 4 × 1.700 PTH per fuse, 2.7 mm pads | PASS |
| **F201/202** ".266 [6.8]" between the two legs of a clip | same | 6.76 | PASS (−0.04 mm; leg 0.51 mm thick in a 1.70 hole) |
| **F201/202** "'L' DIM." for "5mm × 20mm" ".910 (23.1)", outer hole to outer hole (the drawing's arrow ends on the outer holes) | same | 23.11 (310.855 − 287.745) | PASS |
| **F201/202** "ALL MOUNTING DIMENSIONS ARE FOR REFERENCE ONLY. PLEASE VERIFY YOUR FUSE LAYOUT PRIOR TO FABRICATION." | same, header note | No dry fit of a real 3517 pair and a 5 × 20 fuse has been done | NOT CHECKED (dry-fit at goods-in; the board is already in the order set) |
| **F201/202** 3517 "UL rating 15 A", ".020 (.51) Brass, Tin Plate" | Keystone catalog 75 p.52 | F201 5 A T, F202 2 A T | PASS |
| **F201/202** Schurter SPT 5×20: "ø 5.2 +0.1/-0.2 × 20 ±0.5 mm"; no PCB or clip rules | Schurter SPT 5×20 datasheet p.1 | Fits the 5 × 20 clip; F201 and F202 11.5 mm apart → 6.3 mm between fuse bodies for a puller | N-A (no rule) |

---

## 15. Sense flex (B3): J201 tail into Hirose FH12, fuse and NTC pads (pcb, 2026-12-07)
Board: `flex/flex.kicad_pcb` md5 0f60b831 (NextPCB NX-board14). Measured by `flex/dfm_gates.py` gate 5 ("J1 tip vs FH12": ok on this file, 2026-12-07) and the stack in `flex/fab/README.md` A2. Hirose FH12 catalog, Nov.1.2026 print (`datasheets/FH12-12S-0.5SH.pdf`); 12 contacts, bottom contact type.
Written by pcb; fresh independent review (Sonnet pcb-flex-s15-review, 2026-12-07 14:26 UTC): no blockers, 2 majors (missing plating row; stiffener and 0.5 ± 0.1 rows mis-read), fixed below.

| Rule | Maker's words | Source | Our value | Verdict |
|---|---|---|---|---|
| FPC thickness at the contacts | "Adaptive FPC/FFC contact specifications t=0.3±0.05 Gold plated" | FH12 catalog Nov.1.2026, p. 2 | ≈ 0.32 (stack 0.114 + PI 0.175 + adhesive ≈ 0.03), estimate; NextPCB asked to confirm in writing (NX-board14 remark), no answer yet | OPEN |
| Stiffener thickness | "*Set the stiffener thickness to 0.188 (7.5mil) min." | FH12 catalog, p. 10; p. 14 "FH12 Series FPC/FFC Construction (Recommended Specifications)": "Stiffener Polyimide 7 mil 175" plus "Reinforcement material adhesive 30" | PI 0.175 + adhesive ≈ 0.03 = 0.205, the same build as Hirose's own recommended construction (p. 14) | PASS |
| Stiffener length from the tip | "4.5MIN" | FH12 catalog, p. 10 | PI stiffener 10.5 from the tip | PASS |
| Exposed conductor length | "3.5MIN" | FH12 catalog, p. 10 | coverlay edge 3.95 from the tip; fingers start 0.29 from the tip (Hirose draws them to the edge), so exposed = 3.66 ≥ 3.5 | PASS |
| FPC width, 12 contacts | B = 6.5, "B±0.07" | FH12 catalog, p. 10, table | 6.50 ± 0.01 over the first 4.4 mm, ≤ 6.57 to 4.5 (gate 5) | PASS |
| Conductor width and pitch | "0.35±0.03(FPC)", "0.5±0.05" | FH12 catalog, p. 10 | 12 fingers 0.35 at 0.50 (gate 5) | PASS |
| Outer conductor span, 12 contacts | A = 5.5, "A±0.05" | FH12 catalog, p. 10, table | 11 × 0.50 = 5.50 | PASS |
| FPC edge to outer conductor centreline (B − A)/2, "0.5±0.1" | "0.5±0.1" | FH12 catalog, p. 10 | Both 0.5 ± 0.1 callouts on p. 10 are horizontal: FPC edge to the outer conductor centreline, (B − A)/2. Ours (6.50 − 5.50)/2 = 0.50 (re-measured by the reviewer) | PASS |
| Contact plating on the J201 fingers | "Nickel under plated 1 to 5 µm / Gold plated 0.2 µm" | FH12 catalog Nov.1.2026, p. 14 (Recommended Specifications) | ENIG as ordered (NX-board14 read-back: 1 µ" ≈ 0.025 µm gold), ≈ 8× thinner than Hirose recommends | FAIL, open decision for Chris: ask NextPCB for ≥ 0.2 µm gold on the fingers before paying, or accept ENIG (one mating cycle, ZIF) with a bench contact-resistance check |
| FH12 handling precautions (actuator open/close, no load or bend at the connector mouth) | not yet quoted | FH12 catalog precautions | assembly note to write | OPEN (reviewer m5) |
| Bottom-contact face vs BMS J201 | FH12-12S-0.5SH is bottom contact | FH12 catalog | fingers on F.Cu, which faces up on the cells. The tail leaves toward −x and makes one half turn about y (`cad/tower17.py` `sense_flex`: up, then forward), so F.Cu faces down where it enters J201 from the −x edge. Pin 1 (CELL4) is at pack y +27.25 and pin 12 (GND) at 21.75 on both boards; the 12 nets match in order. From the ordered board files, 24 Dec; harness found the same independently. ⚠️ Not yet tried with real parts | PASS (closes reviewer m5) |
| Insertion depth / stop | not stated in the catalog | FH12 catalog, pp. 2–10 | 3.5 placeholder; 2.6 mm slack takes a deeper stop up to 5.0 | OPEN (measure a real FH12-12S-0.5SH) |
| F1–F5 Vishay MFU0603 land pattern | reflow pads Y 0.70, X 0.95, G 0.65, Z 2.05 | Vishay doc 28747 rev 11-Mar-13, p. 3 | KiCad Fuse_0603: Y 0.875, X 0.95, G 0.70, Z 2.45: larger than Vishay's | FAIL, accepted (parts DNP; larger pads only help hand rework; the necks are the fuse) |
| TH1–TH5 Murata NCU18XH103F6SRB land pattern | reflow: gap a 0.6–1.0, pad length b 0.6–0.7, pad width c 0.6–0.8 mm; "Too large of a land pattern will allow too much solder paste" | Murata spec JEWB01BR-5300I (pim.murata.com asset dated 2026-10-08), §6(2) p. 20/24; file datasheets/NCU18XH103F6SRB_JEWB01BR-5300I.pdf | KiCad R_0603_1608Metric on the ordered flex: gap 0.85, b 0.80, c 0.95 | FAIL, accepted (bare flex, no paste: Chris hand-solders the NTCs, so the tombstone/excess-paste risk does not apply; pads 0.10 and 0.15 mm over; ⚠️ Murata's board-bend cracking note: the NTCs sit over a stiffener per flex/design.md item 6, not re-checked here). Bench: inspect fillet ≤ chip height |
| Ring clamp: M3 torque the ring stack takes | no fab number (NextPCB publishes none for flex under a screw); pcb's limit below | `docs/torque.md` "Tap screw (5)": 0.6 N·m, no threadlocker, retorque at 24 h | **max 0.6 N·m**. Preload 1.0 kN at K 0.20 (0.8–1.33 kN for K 0.15–0.25). Bearing stress on the Cu/PI/adhesive/FR4 0.2 stack under the chosen bare ISO 7380 M3 × 5 button head (dk 5.7, bore 3.4: 16.4 mm²): 61 MPa (49–81 MPa); worst case with dk min 5.4 and K 0.15 ≈ 96 MPa (as `docs/torque.md`). Estimate ⚠️: no through-thickness strength of this stack is published. The 24 h retorque takes up adhesive creep | OPEN (bench: one spare-flex ring at 0.6 N·m, retorque at 24 h, check for a cracked pad or a lifted barrel) |
| Ring clamp: bearing face on the pad | pcb rule: ring pad 7.0 ENIG, 35 µm Cu; coverlay opening 6.9 (`flex/fab/README.md`) | flex design | **Smooth face, OD ≤ 6.4** (0.25 per side inside the 6.9 opening, so it doesn't ride on the 50 µm coverlay lip): Chosen (main-battery D10, cb71727): bare ISO 7380 M3 × 5 A2 button head, dk 5.7 ✓, no washer. ISO 7092 M3 washer (6.0) or DIN 912 head (5.5) would also pass. **No serrated head and no Nord-Lock against the flex**: their teeth are deeper than the 35 µm pad copper and cut it. ISO 7089 M3 (OD 7.0) ✗ | PASS (part chosen to the rule; fasteners17 fails any serrated/tooth/Nord-Lock text at the flex tap) |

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

- **N8. Q801/Q802 drain copper is ≈ 0.06–0.18 cm², not the datasheet's 6 cm² test condition** (section 12).
  - Effect: R_thJA is the "minimal footprint" 62 K/W, not 60 K/W. At the real duty (0.84 W for 75 ms, 1.6 mW hold) T_j ≤ 112 °C even as a steady-state bound; with the GV14 economizer failed, ≈ 105 °C at 60 °C ambient ⚠️. Under 150 °C in every case.
  - Fix: none for C1. Rev D backlog: grow the GV14_MID and X2 pours on F.Cu/B.Cu (inside the COIL 2 mm clearance class) to ≥ 1 cm² each.
- **N9. SOT-23 pads are KiCad's IPC-7351 0.60 mm, Diodes suggests 0.80 mm** (Q1001/1002/1101/1102; the same footprint on Q803/1003, Q901–Q904).
  - Effect: none expected. The lead is ≤ 0.5 mm wide, so 0.05 mm side margin; length covers the maker's pad; onsemi's own land is 0.56 wide.
  - Fix: none. Rev D only if the assembler reports SOT-23 defects.
- **N10. J601 sits ≈ 0.55 mm behind the board edge; GCT puts the edge at the shell front.**
  - Effect: the plug overmold still clears the board edge by ≈ 1.3 mm ⚠️ (reading of "1.85 Min"). What matters more is the enclosure wall thickness in front of it: main-battery's scope.
  - Fix: none for C1. Tell main-battery the shell front is 0.55 mm inside the board edge.
- **N11. Mini-Fit plugs: J203 and J205 housings are 1.2 mm apart.**
  - Effect: both latches are pressed from above and pulled straight off the edge, so it works; gripping one plug beside the other is tight.
  - Fix: none for C1. Rev D: ≥ 3 mm between neighbour housings if the edge allows.
- **N12. Molex note 9, no live mating, applies to J203, J204 and J206 (B+ pins).**
  - Effect: procedure only. bringup.md already says "Do not plug or unplug any connector live"; the pack assembly order must connect the BMS harnesses before the B+ tap (or with the pack disconnected) and disconnect in reverse.
  - Fix: main-battery to state it in the version README's assembly order.

## Not checked
1. ESP32 U.FL antenna and cable route inside the enclosure (HDG §1.4.7 housing clearance): mechanical, main-battery's scope.
2. TSD12C (D403): its datasheet has no layout section and refers to TI's ESD Layout Guide, which I didn't read.
3. Molex Mini-Fit Jr J1 footprint against the Molex PCB layout drawing: footprint scope, not datasheet placement.
4. J201 stencil thickness (Hirose 0.15 mm): an order parameter, not in the board file.
5. F201/F202 dry fit of a real Keystone 3517 pair with a 5 × 20 fuse (Keystone: "verify your fuse layout prior to fabrication").

Not re-done here, because it was covered elsewhere:
- buck pin, footprint and thermal (`reviews/pcb23-c1-buck-review.md`);
- decoupling distances for every cap (`reviews/decap-sweep-2026-12-07.md`, whose numbers I reproduced for the caps I sampled).
