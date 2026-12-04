# PCB-23 review: LED eFuse current telemetry (ILM -> LED_IMON -> GPIO5), BMS rev C1

Reviewer: pcb-PCB-23-ilm-review (fresh context, independent), 2026-12-04. Scope: the uncommitted change only
(R1205 100 k ILM -> LED_IMON, C1206 10 n at U501 pin 5 / GPIO5, SNS_RLY + SH_OC re-route, docs).
Sources: TI SLVSE57C (TPS2595x, Apr 2018), ESP32-S3 chip DS v2.2 (esp32s3chip.txt), board/schematic in the working tree.
Nothing in the design was written; DRC ran on a copy in scratch.

**Verdict: PASS. 0 BLOCKER, 0 MAJOR, 2 MINOR, 6 NOTE.** Fit to release once MINOR-2 (doc wording) is fixed; MINOR-1 is optional.

## Check items

| # | Item | Result |
|---|---|---|
| 1a | ILM may be loaded by 100 k + 10 n to an ADC | PASS |
| 1b | 100 k vs ~10 k | PASS (100 k is the right call) |
| 1c | ESP32-S3 ADC range / attenuation / source impedance / sampling | PASS (see NOTE-1, NOTE-2) |
| 2 | Schematic nets, designators, sheet-12 note | PASS |
| 3a | Placement R1205 / C1206 | PASS (NOTE-4) |
| 3b | LED_IMON route, ILM stub, noisy-net proximity | PASS with MINOR-1 |
| 3c | Re-routed SNS_RLY / SH_OC | PASS |
| 3d | DRC + parity, viapad, release_check | PASS |
| 4 | Option D numbers (led-power-617.md §3.5) | PASS (NOTE-5, NOTE-6) |

## 1. Datasheet re-derivation

- Pin 7 ILM, SLVSE57C §6: "dual function pin used to limit and monitor the output current … The pin voltage can also be used to monitor the output load current. Do not leave floating." §9.2 Typical Application (Fig. 58) wires ILM straight to an ADC with no series part. Loading the pin with a high-impedance ADC is the intended use. ✓
- Limit mechanism: Eq. 4, R_ILM = 2000 / (I_LIMIT − 0.04); the limit trips at a fixed V_ILM. At 787 Ω: I_LIM = 2.581 A, V_ILM at limit = 2.58 × 276 µA/A × 787 Ω = 0.560 V.
- DC: ESP32 input = 50 nA max (I_IH/I_IL, DS Table 5-x) → 50 nA × 787 Ω = 39 µV on ILM, 0.007 % of the trip voltage. Limit unchanged. ✓
- Transient: worst case C1206 at 0 V (first enable): diverted current 0.56 V / 100 kΩ = 5.6 µA vs I_ILM 712 µA at the limit = 0.79 %, decaying with τ = 100.8 kΩ × 10 nF = 1.01 ms. Matches the doc's 787 ∥ 100 k = 781 Ω, +0.8 %, 2.58 → 2.60 A (max 2.80 A). tLIM = 250 µs and tSC = 5 µs are internal; the remote 10 nF behind 100 kΩ adds ≤ 0.8 % to the node admittance at any frequency, so the loop response is unaffected. ✓
- 10 kΩ alternative: 787 ∥ 10 k = 729.6 Ω → +7.9 % for ≈ 0.1 ms (max ≈ 2.99 A + 0.45 A board = 3.44 A vs the 3.4 A buck valley budget). A GPIO driven low by mistake would hold that permanently. **100 kΩ is the right call**; the only costs are ±5 mV offset from leakage (NOTE-1) and a 1 ms time constant, both acceptable for telemetry.
- GPIO driven high by mistake: 3.3 V / 100.8 kΩ = 32.7 µA → ≡ 0.118 A of output current → limit falls ≈ 4.6 % (safe side). ✓ (doc says ≈ 5 %)
- ILM open/short detection (§8.3.5): R1201 still sets the pin; unaffected. ✓
- ADC: V_ILM max at the max limit = 2.78 A × 304 µA/A × 787 Ω = 0.665 V < 850 mV ATTEN0 range (DS v2.2 Table 5-6, ±5 mV calibrated). At 2 A typ 0.434 V. ✓
- Sampling: SAR sample cap ≈ pF vs 10 nF → per-sample droop < 0.1 %; mean error ≈ f_s × C_s × R = 1 kSPS × ~5 pF × 100.8 kΩ ≈ 0.05 %. ✓ at ≤ 1 kSPS (NOTE-2).
- GPIO5: no strap, no pull at reset (DS Table 2-1: GPIO5 has no WPU/WPD), ADC1_CH4 (usable with Wi-Fi). ✓

## 2. Schematic

- Generators: s12 adds R1205 (ILM -> LED_IMON) and C1206 (LED_IMON -> GND) **after** the existing parts; s05 moves pin 5 from NC to LED_IMON (input). Board pads confirm: U1201-7 / R1201-1 / R1205-1 = Net-(U1201-ILM); R1205-2 / C1206-1 / U501-5 = /LED_IMON; C1206-2 = GND. ✓
- WROOM-1U pin 5 = IO5 ✓.
- Designators: sheet 12 refs before = C1201-5, D1201, R1201, R1203, R1204, U1201-2; after = same + R1205, C1206. No footprint moved on the board (all 180 existing refs at identical x/y/θ). Only #PWR power-symbol numbers shifted on s13 (cosmetic). ✓
- Sheet-12 note: 0.43 V at 2 A, ADC1_CH4, 0 dB 0–850 mV, 781 Ω (−0.8 %), τ = 1 ms, SLVSE57C 9.2 — all correct. (Strictly "the limit rises 0.8 %" rather than "−0.8 %" of R; the R statement is right.) ✓
- BOM/CPL: R1205 on the CRCW0603100KFKEA line, C1206 on the CC0603KRX7R9BB103 line (X7R 50 V), both in bms-cpl.csv; fab-notes 182 placements / 169 assembled updated. ✓

## 3. Layout

- R1205 at (200.3, 142.5) F.Cu, 4 mm above R1201. C1206 at (220.83, 113.0), ≈ 6 mm from U501 pad 5 (220.83, 118.95).
- ILM branch (new): R1201-1 → via (201.1, 147.35) → B.Cu 2.1 mm → via (201.2, 145.2) → F.Cu → R1205-1. ≈ 5.9 mm, 2 vias. Original U1201-7 → R1201 path unchanged (F.Cu, ≈ 1.7 mm).
- LED_IMON: 39.1 mm, 0.2 mm, 5 vias, mostly B.Cu under the module (In1 = GND plane reference). Nearest other nets within 0.5 mm: GND, +3V3, BQ_REG1, FLEX_NTC5_ADC, FLEX_NTC4_ADC pad, SH_MISO (B.Cu); within 1 mm: VBUS, SNS_RLY, BQ_REG2, PRE_EN1. None of LED_DATA, LED_5V_SW or the buck SW node (U301 at 239, 147; zone + L301) within 2 mm; the route stays ≥ 17 mm from SW. ✓
- SNS_RLY 77.1 → 74.8 mm (4 vias, unchanged count); SH_OC 66.5 → 66.6 mm (2 vias). Both DRC-clean. ✓
- DRC copy (`kicad-cli pcb drc --severity-all --schematic-parity`): **3 violations = the 3 known lib_footprint_mismatch warnings (2× Mini-Fit, 1× WROOM-1U); 0 unconnected; 0 parity.** ✓
- viapad.py (copy): via-in-pad 0. ✓ release_check.py bms: **PASS** (Gerber webs, hole-to-copper, fab-notes claims). ✓

## 4. Option D numbers (led-power-617.md §3.5)

- 309 × 2.23 mA = 0.689 A; 617 × 1 mA = 0.617 A; + 0.45 A = 1.76 A ✓. Burst light ≤ 2.39 − 0.62 = 1.77 A ✓.
- Caps: 1.3 + 0.45 = 1.75 A; 1.9 + 0.45 = 2.35 A ✓. Per-LED burst (1.9 − 0.62) / 308.5 = 4.15 mA vs 5.47 mA = 0.76× ✓; typical 2.24 mA = 1.00× ✓.
- U301 fit P = a + b·I² through (1.2 A, 0.33 W) and (2.45 A, 0.88 W): b = 0.1205, a = 0.156 ✓. 1.76 A → 0.530 W → TJ 60 + 0.53 × (60.2 … 112.2) = 92 … 120 °C ✓; linear interpolation 0.576 W → 95 … 125 °C ✓. 2.35 A → 0.822 W → 109 … 152 °C ✓ (correctly ⚠️-flagged; JEDEC case exceeds 150 °C at steady state).
- Firmware cap 1.9 A reading → ≤ 2.11 A real with G_IMON 249 µA/A ✓ < 2.39 A.

## Findings

**MINOR-1 — ILM branch on B.Cu next to the shunt SPI.**
Where: Net-(U1201-ILM), B.Cu segment (201.2, 147.25)–(201.2, 145.2) and its 2 vias; within 0.5 mm of /SH_NSS and ≤ 2 mm of /SH_MOSI, /SH_MISO on B.Cu.
Rule: SLVSE57C §10.1 Layout Guidelines: R_ILM routing "as short as possible to reduce parasitic effects on the current limit … These traces must not have any coupling to switching signals on the board."
Impact: small. 787 Ω node, ~0.1 pF coupling → ns-scale spikes of ≲ 0.1 V on a comparator with 250 µs tLIM; no expected effect on the limit. But it is a new deviation from TI's rule on the most sensitive node of the eFuse, and the stub (≈ 5.9 mm, 2 vias) is 3× the original R_ILM trace.
Fix (optional, next touch of this area): move R1205 so pad 1 lands on the U1201-7/R1201-1 F.Cu trace (e.g. beside R1201-1, east of x ≈ 201) and route ILM→R1205 ≤ 2 mm on F.Cu with no vias; put the 100 k's long side on LED_IMON, which is low-impedance at HF (10 nF) and isolated by 100 k. Otherwise accept as-is and note it in the bench list.

**MINOR-2 — esp32-pinmap.md GPIO5 row understates a driven pin.**
Where: lanes/pcb/bms/design/parts/esp32-pinmap.md, GPIO5 row: "a driven pin moves the limit node by ≤ 0.8 %".
Rule: own derivation in led-link.md §4a: driven low = +0.8 % (787 ∥ 100 k), driven high = 32.7 µA → limit −4.6 %.
Fix: "Input only: never drive it or enable its pull-up (driven low: limit +0.8 %; driven high: limit −4.6 %; internal pull-up ≈ −3 % and a +0.25 V reading offset)."

**NOTE-1 — leakage offset not in the error budget.** I_IH/I_IL ≤ 50 nA (DS Table 5-x) × 100.8 kΩ = ±5 mV ≡ ±23 mA, the same size as the ADC's ±5 mV. Add it to led-link.md §4a accuracy. Firmware should zero the reading with LED_EN low (removes both offsets).

**NOTE-2 — ADC rate.** The < 0.1 % sampling-droop claim holds at ≤ 1 kSPS; ESP-IDF continuous mode defaults can be 20 kSPS+ (≈ 1 % low at 20 kSPS × ~5 pF × 100 kΩ). Firmware: one-shot or ≤ 1 kSPS on CH4, and never enable the internal pull-up/pull-down on GPIO5.

**NOTE-3 — firmware cap margin is better than stated, and can be made tolerance-free.** Worst stack with R1201 1 %, ADC ±5 mV, leakage ±5 mV: 1.9 A reading → ≤ 2.17 A real < 2.39 A ✓ (doc counts only G_IMON → 2.11 A). Also, the limit trips at a fixed V_ILM (≈ 0.56 V), so G_IMON and R_ILM errors cancel between the reading and the limit: a cap expressed as a fraction of V_ILM-at-limit (e.g. 1.9/2.58 × 0.56 V = 0.41 V) has margin independent of G_IMON. Worth saying in §4a.

**NOTE-4 — C1206 is 6 mm and 2 vias from pad 5**, reached by a B.Cu branch rather than at the pin. Electrically fine for a 1 ms charge reservoir; the docs ("at the ESP32 pin") are slightly generous.

**NOTE-5 — 1 ms averaging vs SK6805 PWM.** The eFuse limits instantaneous current; LED_IMON averages over ~1 ms, comparable to the SK6805 PWM period. Frame-aligned PWM peaks can exceed the averaged reading; the 0.49 A (1.9 → 2.39 A) headroom covers random phases but is unverified. In current limit the TPS259530 regulates (dims) and only latches on thermal shutdown, so a brief peak is not a latch. Bench item alongside the power-up flash ⚠️.

**NOTE-6 — burst duration.** §3.5 says bursts "seconds" until the bench case-temperature test. Give firmware a number (e.g. ≤ 5 s on / ≥ 20 s at ≤ 1.3 A) so the 152 °C JEDEC-case steady state can't be reached; confirm on the bench.

Power-up: ESP32 GPIO5 has a 60 µs low glitch at power-up (DS Table 2-2); through 100 kΩ into 10 nF it is invisible on ILM, and LED_EN is low then anyway. No action.

## Disposition (pcb helper, 2026-12-04)
- m2 (pinmap wording): fixed in esp32-pinmap.md GPIO5 row.
- m1 (ILM branch 5.9 mm, B.Cu segment near SH_NSS): accepted for rev C1. SH_NSS is a slow chip select; coupling into a 787 Ω node is millivolts at most for ns edges and the limit loop is µs. Revisit if R1205 is moved in a later re-spin.
