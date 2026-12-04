# 5 V buck (B+ → 5 V): TI TPS62933DRLR (rev C1)

**Pick (rev C1, 2026-12-04, PCB-23):** TI **TPS62933DRLR**, 3 A, 30 V, SOT-583 (DRL, leaded, 0.5 mm pitch), RT to GND (1.2 MHz), FB divider 52.3k / 10k, L 3.3 µH and all capacitors kept. Chris: "I wouldn't mind a respin to delete the WQFN, please remember my preference for hand solderable parts when it's easily swappable in place of the QFN version." The rev C part (LMR604305, WQFN-HR) quoted 7-18 days at NextPCB and is never hand-solderable. §C1 holds the new design; §1-9 below are the rev C (LMR60430) audit, kept for the record. **What it costs:** shutdown 2 µA typ with no maximum in the datasheet (R2 asks ≤ 2 µA guaranteed): sleep typ 4.6 → **5.9 µA** (intent §4 ≤ 10 µA typ: met); the max-sum budget loses its U301 term (⚠️ bench-measure).

## C1. Rev C1 design: TPS62933DRLR
### C1.1 Requirements (same R1-R5 as §1, plus)
| # | Requirement | From |
|---|---|---|
| R6 | Hand-solderable (leaded) when it is an easy swap; no WQFN/QFN | Chris 2026-12-03 and 2026-12-04 (PCB-23) |
| R7 | In stock at LCSC (NextPCB sources there; ≤ 7 days) | team lead, PCB-23 |

### C1.2 Candidates (stock: LCSC product API and DigiKey API, 2026-12-04 ~19:45 UTC)
| Part | Package (hand-solder) | VIN abs [V] | I [A] | Shutdown typ / max [µA] | LCSC stock | Datasheet | Verdict |
|---|---|---|---|---|---|---|---|
| **TPS62933DRLR** (TI) | SOT-583 leaded 0.5 mm ✓ | 32 | 3 | 2 / **none given** | **21,463** (C3200405); DigiKey 53,453 | SLUSEA4D, full −40…150 °C EC table, land pattern | **✓** (R2 typ only) |
| SY8303AIC (Silergy) | TSOT-23-8, 0.65 mm ✓✓ | 40 | 3 | 1 / **2** (25 °C) | 91,839 (C97054) | "AN_SY8303 Rev 0.9A", 2015, "Confidential, prepared for customer use", 25 °C-only table, no land pattern, no thermal curves | ✗ datasheet quality (owner rule: no sketchy datasheets). Meets R2 on paper; runner-up |
| LMR51430XDDCR (TI) | SOT-23-6 ✓✓ | 36 | 3 | 3 / **15** | 12,816 | TI (in repo: datasheets/LMR51430.pdf) | ✗ R2 (15 µA max alone breaks the 10 µA board budget) |
| TPS563300DRLR (TI) | SOT-583 ✓ | 28 | 3 | 2 / none | 9,982 | TI (datasheets/TPS563300.pdf) | ✗ no gain over TPS62933, lower VIN abs |
| MP2338GTL (MPS) | SOT-583 ✓ | — | 3 | not read | 1,929 | not read | not tried: no reason to leave TI |
| AP63300QWU (Diodes) | TSOT-26 ✓✓ | 32 | 3 | 1 / ⚠️ not read | **1** | — | ✗ stock |
| LMR51440/51450 (TI) | WSON-12 ✗ | | 4/5 | | 3,251 / 14,037 | | ✗ R6 |
| AP63357 (Diodes) | V-DFN ✗ | | | 1 / 3 | 4,985 | | ✗ R6 |
| LMR604305 (rev C) | WQFN-HR ✗ | 42 | 3 | 0.7 / 1 | NextPCB 7-18 days | SNAS875E | ✗ R6, R7 |

### C1.3 Path taken
- Rev C chose LMR604305 for its guaranteed 1 µA shutdown (§2); TPS62933 was the documented fallback (§6, then at 500 kHz / 6.8 µH).
- Rev C1 keeps L301 (SRP5030TA-3R3M, Isat 8 A) and both cap banks by running at **1.2 MHz (RT = GND)**: TI Table 10-2 lists exactly 3.3 µH / 20 µF eff for 5 V at 1200 kHz. 500 kHz would need a 6.8 µH inductor with Isat ≥ 5.8 A, a bigger footprint and more layout change.
- Hand-solderability: the KiCad SOT-583-8 land (= TI DRL0008A) is lengthened 0.3 mm outward (`bms:SOT-583-8_HandSolder`): iron access to each lead, inner pad edge unchanged; width 0.28 (TI 0.30, lead 0.17-0.27) with mask margin 0.03 → mask web 0.16 mm ≥ 0.127 (NextPCB black).

### C1.4 Pins and externals (DRL, SLUSEA4D Table 7-1)
| Pin | Name | Connect | Note |
|---|---|---|---|
| 1 | RT | GND (under the body to pin 4) | < 1 kΩ → 1.2 MHz (1.0-1.35) |
| 2 | EN | REG1 via R307 10k; R301 100k to GND | floats high if open: pull-down mandatory |
| 3 | VIN | +BATT; C301 100n at the pin, C302/C303 4.7 µF 50 V | abs 32 V vs 24.4 V clamp ✓ |
| 4 | GND | GND pour (full), via | |
| 5 | SW | L301, C304 | |
| 6 | BST | C304 100 nF 50 V to SW | ≥ 16 V X5R/X7R (§10.2.2.5) |
| 7 | SS | **C307 47 nF** to GND | ≥ 6.8 nF, never float |
| 8 | FB | **R302 52.3k** to +5V, **R303 10k** to GND | |

### C1.5 Calculations (`design/calc/buck_5v_tps62933.py`, output `buck_5v_tps62933.out`)
| Item | Result | Source |
|---|---|---|
| VOUT | 0.8 × (1 + 52.3/10) = **4.984 V**; worst 4.795-5.178 V (VFB 784-816 mV, 1 % R, IFB) | Eq 14, §8.5 |
| Duty limits | tON 152 ns at 24.4 V / 1.35 MHz (min 70); tOFF 370 ns at 10 V (min 140): no foldback | Eq 7-8 |
| Ripple | ΔIL 0.83 A p-p at 14.6 V (K 0.28), 1.00 A at 24.4 V, worst 1.51 A (L −20 %, 1.0 MHz) | Eq 15 |
| Inductor | IL_PEAK 3.42 A, RMS 3.01 A (Irms 5 A); Isat 8 × 0.8 = 6.4 A ≥ IHS_LIMIT max 5.8 A ✓ | Eq 17-18, §10.2.2.7 |
| Valley limit | 2.9 A min + ripple/2 → 3.22 A DC at 10 V (≥ 3 A ✓, 7 % margin) | §8.5 ILS_LIMIT |
| COUT | 28 µF eff ≥ Eq 21 15.1 µF (1.5 A step, 250 mV) and Table 10-2 min 10 µF; ripple 3.1 mV | Eq 20-21 |
| CIN | ripple 95 mV at 3 A; RMS 1.5 A over two 1206 | Eq 22-23 |
| Soft start | 47 nF → 5.8-8.4 ms; COUT charge 24 mA | Eq 6 |
| EN | on 3.02 V (> 1.28, ≤ 5.5 rec, < 6 abs); off 0.21 V with Ip + Ih 2.1 µA × 100k (< 1.1 V) | §8.5 |
| Thermal (after review M1) | IC loss from TI's measured efficiency (Fig 8-19) and hot RDS(on) (Fig 8-3/8-4): **1.19 W at 3 A / 14.6 V → TJ 131 °C (EVM RθJA 60.2) … 193 °C (JEDEC 112.2)**; 0.88 W at 2.45 A → 113-159 °C; 0.33 W at 1.2 A typ → 80-97 °C (60 °C board air). **3 A continuous at 60 °C is not shown.** Real load: 1.2 A typ; 2.45 A only with the LEDs held at the 10 W cap. Copper added: 3 GND vias at pin 4, 1 in the pin-1 island, 0.3 mm under-body GND link, 2 +BATT vias at C301 | §8.4, Fig 8-19, review M1 |
| +5V rail | ≈ 42 µF eff with C1202 (2 × TI typical): start-up and loop ⚠️ bench; 1.5 A step dip ≈ 90 mV → 4.705 V at the DC corner vs 4.7 V shunt min (LED steps are slow PWM ramps) | Eq 21, review m4/m5 |
| Sleep | ISHDN 2 µA typ, **no max**; Fig 8-2 reads 2.2-2.35 µA at 25 °C: board 4.6 → **5.9-6.2 µA typ** | §8.5 |

### C1.6 Layout (§12.1)
- C301 100 nF across VIN-GND (pins 3-4) at 1.0 mm; C302/C303 behind it; one +BATT via (235.75, 145.2) since C301 moved 0.4 mm left for the EN escape.
- SW: 0.28 mm out of the pin, then 0.8 mm to C304 and into the L301 SW pour; BST 0.28 mm to C304 (C304 now vertical beside pins 5-6).
- FB divider and SS cap on the right, away from SW; FB senses +5V at the via (245.2, 146.9) on the +5V feed to D302 (≈ 3 mV drop at the LDO's current).
- RT to GND runs under the body between the pad rows (0.81 mm gap, 0.2 mm track, 0.30 mm clearance).
- No exposed pad on SOT-583: heat leaves through the pins. After review M1: pin 4 full to the F.Cu pour with 3 GND vias within 1.5 mm, a GND via in the pin-1 island (238.6, 145.45), the under-body pin 1-4 link 0.3 mm, and two +BATT vias at C301.
- Paste only on TI's 0.67 mm stencil length (aperture pads), copper 0.97 mm for the iron (review m3).

### C1.7 Open
- ⚠️ Shutdown has no datasheet maximum: bench-measure board sleep (bringup).
- ⚠️ **Thermal:** case temperature at 2.5 A and 3 A continuous in the closed box (bench). Until that passes, firmware should hold the LED rail to its 5 W default for continuous use (10 W only in bursts) ⚠️ firmware owner; TI's "TPS62933 Thermal Performance with SOT583 Package" application report (cited in SLUSEA4D §10.2.2.8) not read.
- Buy: LCSC C3200405 (USD 0.53 @1, 2026-12-04), DigiKey TPS62933DRLR (USD 1.70 @1). R302 is **UNI-ROYAL 0603WAF5232T5E** (LCSC C23198, 180,700, 2026-12-04; review m1: the Yageo part was only confirmed at DigiKey).

# Rev C record: LMR604305 (superseded by C1)

## 1. Requirements
| # | Requirement | From |
|---|---|---|
| R1 | VIN 10.0–14.6 V; survives 20 V design max and the TVS clamp (24.4 V) | intent §2, [input-protection.md](input-protection.md) |
| R2 | ≤ 2 µA from B+ with EN low | team lead; intent §4 (≤ 10 µA board) |
| R3 | EN driven by BQ76952 REG1 (3.3 V, [bq76952.md](bq76952.md)) | v14-design-notes §9 |
| R4 | **Up to 3 A continuous**; real load ≤ 2.45 A peak (LEDs 2 A at the 10 W cap + ESP32, shunt, logic ≈ 0.45 A) | Chris 2026-11-27; intent J5 |
| R5 | 5 V within 4.7–5.3 V (Tesla shunt) | tesla-shunt.md §3 |

## 2. Candidates (datasheets in `datasheets/`, DigiKey API checked 2026-11-27)
| Part | VIN rec / abs [V] | I [A] | Shutdown typ / max [µA] | Package | Stock | Verdict |
|---|---|---|---|---|---|---|
| **LMR604305SBRAKRQ1** (TI) | 36 / 42 | 3 | 0.7 / **1** (T_J 25 °C) | WQFN-HR-9 2.5 × 2 | in stock | **✓** |
| TPS62933DRLR (TI, starting point) | 30 / 32 | 3 | 2 / **none given** | SOT-583 | in stock | Fallback: R2 only typical |
| LMR43620 (TI) | 36 / 42 | 2 | 0.25 / 1 (−40…150 °C) | VQFN-HR-9 2 × 2 | **not stocked** (all variants queried, long lead) | ✗ stock; no 3 A |
| AP63357DV-7 (Diodes) | 32 / 35 | 3.5 | 1 / **3** | V-DFN3020-13 | in stock | ✗ R2 max |
| LMR51430 (TI) | 36 / — | 3 | 3 / 15 | SOT-23-6 | in stock (X variant) | ✗ R2 |
| TPS563300 (TI) | 28 / — | 3 | 2 / none given | SOT-583 | in stock | ✗ no gain over TPS62933 |
| TPS629210 (TI) | 17 / **18** | 1 | 0.25 / 1.5 | SOT-583 | in stock | ✗ R1, R4 |
| AP63200 | — | 2 | 1 / 3 | TSOT23-6 | not stocked | ✗ |

**Not tried:** ADI LT8609/LT8610 class and MPS parts (higher cost, no reason to leave TI), 3 A modules.

## 3. Identity
| Item | Value |
|---|---|
| Datasheet | SNAS875E, Feb 2025, rev. Aug 2026 (`LMR604305SBRAKRQ1.pdf`). Read: §4–8 |
| Orderable | **LMR604305SBRAKRQ1**: 3 A, 5 V fixed/adj, spread spectrum, B variant (UVLO rising 3.5 V, 1 V hysteresis), RAK |
| Lifecycle | ACTIVE (ti.com part-details page and DigiKey API, 2026-11-27) |
| Footprint | ⚠️ **No KiCad library footprint.** Draw it from the datasheet's RAK0009A land pattern (HotRod: no thermal pad, odd pad shapes) |
| Second source | TI only. Pin-compatible family 0.6–6 A (LMR60440 etc.), same footprint |

## 4. Pins and externals (RAK)
| Pin | Name | Connect | Note |
|---|---|---|---|
| 1 | VIN | B+ (after TVS); CIN_HF + CIN at the pin | 50 V parts (§8.2.2.4) |
| 2 | PGND | ground plane, via array | |
| 3 | SW | L1, CBOOT | do not drive externally |
| 4 | BOOT | CBOOT 100 nF to SW | ≥ 10 V (§8.2.2.5) |
| 5 | PG | open | optional (§7.3.8). A pull-up would only add load |
| 6 | FB | 5 V rail directly (fixed-output mode, §7.3.5) | sense at COUT, away from SW |
| 7 | MODE/SYNC | GND = auto (PFM) | **must not float** (§7.3.4) |
| 8 | RT | 33.2 kΩ to GND → 1 MHz | |
| 9 | EN | BQ REG1 net, plus **100 kΩ to GND** | thresholds 1.15–1.35 V rise, 0.9–1.1 V fall |

| Ref | Part | Value | Footprint | Stock |
|---|---|---|---|---|
| L1 | Bourns SRP5030TA-3R3M | 3.3 µH, DCR ≤ 38 mΩ, Irms 5 A, Isat 8 A (−20 %), 5.7 × 5.2 × 3 mm | `Inductor_SMD:L_Bourns_SRP5030T` ⚠️ verify TA land pattern | in stock |
| C_IN ×2 | TDK C3216X7R1H475K160AE | 4.7 µF 50 V X7R 1206 | `Capacitor_SMD:C_1206_3216Metric` | in stock |
| C_INHF | Yageo CC0603KRX7R9BB104 | 100 nF 50 V X7R 0603 | `Capacitor_SMD:C_0603_1608Metric` | in stock |
| C_OUT ×2 | Murata GRM31CZ71C226ME15L | 22 µF 16 V X7R 1206 | `Capacitor_SMD:C_1206_3216Metric` | in stock |
| C_BOOT | CC0603KRX7R9BB104 | 100 nF | 0603 | |
| R_T | 1 % | 33.2 kΩ | 0603 | |
| R_EN | 1 % | 100 kΩ | 0603 | |

## 5. Calculations
**Frequency** (B variant, §7.3.3): f_sw = 1 / (R_T × 2.825×10⁻¹¹ + 69.6 ns) = 1 / (937.9 + 69.6 ns) = **993 kHz** (table 8-2 uses 33.2 kΩ for 1 MHz).

**Inductor** (Eq. 8), VIN 14.6 V, VOUT 5 V:
- ΔI = (14.6 − 5) × (5/14.6) / (3.3 µH × 993 kHz) = **1.00 A** (33 % of 3 A; target 20–40 %). At 20 V: 1.14 A.
- Peak at 3 A = 3.5 A. I_sat 8 A ≥ high-side limit max 7.5 A (§8.2.2.2: don't saturate in a short) ✓
- Subharmonic minimum (Eq. 9): 0.34 × 5 / 0.993 MHz = 1.71 µH; TI asks 2× = 3.4 µH. 3.3 µH is TI's own table value for 5 V / 1 MHz (nominal 3 % under) ✓
- Copper loss at 2 A: 4 × 0.038 = 0.15 W.

**Capacitors, DC bias** (maker curves, typical):
| Cap | Nominal | Bias | Effective |
|---|---|---|---|
| C3216X7R1H475K160AE | 4.7 µF | 14.6 V | ≈ 3.3 µF each (TDK product page graph, read by eye) → 6.6 µF |
| GRM31CZ71C226ME15L | 22 µF | 5 V | ≈ −27 % → 16 µF each (Murata characteristic data; 0.5 Vrms) → 32 µF, ≈ 28 µF at small ripple ⚠️ |

- COUT rated 44 µF matches table 8-2 (44 µF rated for 1 MHz / 5 V; TI assumed 16 V X7R) ✓
- Output ripple (Eq. 10): ΔI / (8 f C) = 1.0 / (8 × 993k × 28 µF) = **4.5 mV** + ESR ≈ 1 mV ✓
- Input ripple (Eq. 11), 10 V, 3 A: 0.25 × 3 / (6.6 µF × 993k) = 114 mV ✓. RMS ≈ 1.5 A, shared by two 1206 ✓

**EN:** leakage ≤ 665 nA × 100 kΩ = 67 mV < 0.9 V ✓. REG1 load 33 µA ✓. The external resistor is needed: REG1 is only ≈ 10 MΩ to VSS in SHUTDOWN (BQ §12.3.2), and 665 nA × 10 MΩ would enable the buck.

**FB divider (only if the adjustable mode is used instead):** R_T 100 kΩ, R_B = 100k × 1/(5 − 1) = 25 k → **24.9 kΩ** → VOUT = 1.00 × (1 + 100/24.9) = **5.016 V**. Fixed mode needs no divider and draws less.

**Output accuracy:** 4.90–5.075 V (fixed 5 V, FPWM) ✓ R5. LDO abs max 6 V: 5.075 V + transient ✓.

**Load budget and margin:**
| Load on 5 V | Typical [A] | Peak [A] |
|---|---|---|
| LED board (J5, firmware cap 5 W / 10 W) | 1.0 | 2.0 |
| 3.3 V via the LDO (ESP32 + logic) | 0.13 | 0.37 |
| Shunt, translator, buffers, relay pulses | 0.06 | 0.08 |
| **Total** | **≈ 1.2** | **≈ 2.45** |
Rated 3 A: **margin 0.55 A (18 % of rating) at the peak**, 60 % typical. The LED eFuse limits at ≤ 2.78 A, so even a shorted LED cable keeps the total under the 3.4 A minimum valley limit ([led-link.md](led-link.md)).

**Input current:** 3 A out → 15/(0.93 × 10 V) = 1.6 A from B+. With the worst GV14 pick-up (5.2 A cold at 14.6 V, 75 ms; review m14) the 5 A ATM sees ≈ 6.5 A for 75 ms (130 %) ✓.

**Thermal at 3 A continuous** (typical efficiency curves §8.2.3, 12 V in, 5 V out, TI circuit): ≈ 94.5 % at 400 kHz (Fig. 8-9), ≈ 92 % at 2 MHz (Fig. 8-7); ≈ 93 % assumed at 1 MHz ⚠️.
- Total loss 15 W × (1/0.93 − 1) = 1.1 W; inductor copper 9 × 0.038 = 0.34 W; **IC ≈ 0.75 W**.
- At 60 °C board air: θJA 55 °C/W (assumed 4-layer board) → **≈ 101 °C** ✓; JEDEC 84.5 °C/W → 123 °C ✓ (limit 150 °C). TI shows the 4 A sister part at 3 A to 125 °C ambient on its EVM (Fig. 8-13).
- Option not taken: 400 kHz (RT 86.6 k, L 8.2 µH, COUT 54 µF) saves ≈ 0.25 W but needs a bigger inductor. Switch if the bench runs hot.

## 6. Fallback: TPS62933DRLR (SOT-583, `Package_TO_SOT_SMD:SOT-583-8`)
| Item | Value |
|---|---|
| Datasheet | SLUSEA4D (rev. Aug 2022), ACTIVE |
| FB | R_T 53.6 k / R_B 10.2 k → 0.8 × (1 + 53.6/10.2) = **5.004 V** (§10.2.2.2) |
| L | 6.8 µH at 500 kHz (RT open); ΔI = 0.97 A; Isat ≥ 5.8 A (SRP5030TA-6R8M class ⚠️ not audited) |
| C | CIN 2 × 4.7 µF + 100 nF; COUT 2 × 22 µF (typ effective 20 µF, min 10 µF ✓); CBOOT 100 nF |
| SS | 33 nF → 4.8 ms (min 6.8 nF, never float) |
| EN | abs max **6 V** (REG1 3.3 V ✓); 100 k pull-down: 0.7 µA × 100 k = 70 mV ✓ |
| Gaps | shutdown 2 µA typical only; VIN abs 32 V (✓ vs 24.4 V clamp) |

## 7. Absolute maximum vs worst case (LMR60430)
| Pin | Abs max | Worst case | |
|---|---|---|---|
| VIN | 42 V | 24.4 V (TVS at 16 A) | ✓ |
| EN | 42 V | 3.3 V (REG1) | ✓ |
| FB | 20 V | 5.1 V | ✓ |
| BOOT−SW | 5.5 V | internal | ✓ |
| MODE/SYNC, RT | 42 V (rec. 5.5 V) | 0 / bias | ✓ |

## 8. Layout (§8.4) → placement rules
- CIN_HF then CIN directly across pins 1–2, shortest loop; solid ground plane on layer 2.
- CBOOT short and wide at pins 3–4. SW copper small.
- FB trace from COUT, away from SW and L1.
- Wide VIN/VOUT/GND, thermal vias into inner planes. TI asks 1–2 oz outer copper ⚠️ check the stack-up.

## 9. Open
- ⚠️ Draw and check the RAK0009A footprint (gate item).
- ⚠️ Bench: case temperature at 3 A continuous in the closed box; copper per §8 (thermal vias, 1 oz outer minimum).
- ⚠️ Shutdown max is specified at 25 °C only.
- Price: not recorded (public repo).
Buy: ti.com / DigiKey by MPN.
