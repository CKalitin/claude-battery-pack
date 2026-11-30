# Design review, pass 4: BMS rev B layout (2026-11-30, main-battery-review-layout)

Basis: `lanes/pcb/bms/hw/bms.kicad_pcb`, **md5 24a82849b8f2538dc0f031c8016e338e**. The clone first held the old rev A board (bdf9dcf0) and was pulled during my start-up; I reviewed a snapshot with the right md5. I exported the netlist, DRC, ERC and gerbers myself (kicad-cli 10.0.8) and measured copper with my own script (shapely on tracks, pads, vias, fills). Read-only. No Freerouting, CAD, FE or Blender.

Labels: **[board]** = verified on the board or netlist, **[ds]** = I read it in the maker's datasheet, **[doc]** = the repo says so, **[calc]**, **est.**, **not checked**.
Coordinates are KiCad mm. Pack x = KiCad x − 205, pack y = 145 − KiCad y.

## 1. Verdict
**FIX LIST, no full re-route.** 0 blockers, 6 majors, 14 minors. About five local moves; a whole-board re-route isn't justified.

- **Interlock netlist and copper match E1** [board]. U802.5 and U1002.5 are on BQ_REG2 only, U801.5 and U1001.5 on +5V. The two FET stacks have no shared net except the intended middle node, and no pour, via or jumper joins them.
- **No single fault I walked closes the coil while the BQ is holding DDSG low, with three exceptions:** an X2-to-GND short (L1), a +5 V overvoltage that also destroys the BQ (L3, not bounded), and Q802's own short with the ESP32 asking for "on".
- **But the AND is weaker than its name.** DDSG is high whenever there is no fault, so about six single ESP32-side faults *do* close the contactor, uncommanded and without precharge, on a healthy awake pack (L2).
- **The brief says DDSG and REG2 share a route. They don't** [board]. The closest approach is 0.33 mm at U401's pins; elsewhere they are more than 1 mm apart. REG2's bad neighbour is **+5V** (L4).
- DRC with refilled zones 0/0/0, ERC 0 errors and 1 warning [board].

## 2. Findings

### MAJOR
**L1. X2 is the one net where a single bridge to GND energises the coil and nothing can open it. It has 0.5 mm, less than the charger relay gets.** [board]
- COIL class clearance 0.5; GND pour sits 0.50 mm from X2 along its whole F.Cu path: 2.0 mm trunk (302.2,124.9) → (292.5,145.1), J204.2 on F, B and In1; +BATT at 0.50 on In2. The charger relay X node gets 1.25 and its MID gets 0.6, for a less dangerous output and a similar voltage (X2 ≈ 70 V at turn-off [doc]).
- IPC-2221 B2 (uncoated) for 51–100 V is 0.6 mm (value from memory, est.). J204.2's solder joint is uncoated.
- The sense resistor R807 (302.2,110.5) sits 14 mm from Q801, so X2 makes an extra ≈ 18 mm, 0.5 mm wide loop round Q802 and its GND vias: (303.1,124.9) → (306,123.5) → (306,113.4) → R807.1. That is exposure with no function.
- The 5 A fuse doesn't clear it (hold is 0.23 A). It is found only by SNS_GV14 reading low with both gates off.
- MID (Q802 drain) to GND: 0.44 at the land pattern, a bridge there removes the BQ half only.
- Fix: COIL pour clearance 1.25 mm (X2 and MID; land patterns excepted), R807 + D802 moved beside Q801's drain (about (297–300,127)) so X2 ends at Q801. 0 parts. There is room: the area is empty.
- The harness is the same fault: the X2 lead must never be bundled where it can chafe on pack −.

**L2. "ESP32 AND BQ" means "ESP32 AND no fault". Say so, or make it a real two-key.** [board][doc]
- `parts/bq76952.md` row 14b: FET_EN = 1 from OTP; bench step 7: "DDSG and DCHG high with no fault". So Q802 is **on** whenever the BQ is awake and healthy.
- Single faults that then close the GV14 uncommanded, with **no precharge**, into the inverter capacitors: Q801 D-S short, Q801 D-G short, U801 output stuck high, GPIO41 stuck high, GV14_EN shorted to a high net, +5 V overvoltage. bench-checks "Residual after E1" admits only the last one.
- One of these is a layout neighbour: **GV14_EN runs 0.30 mm from IO0 for 4.5 mm** (near (223,129.7)). IO0 is pulled up at reset (≈ 45 k, est.) against R801 100 k ≈ 2.3 V, above the LV1T34's V_IH 2.03–2.11 V [ds]. One etch bridge there turns Q801 on at every ESP32 reset [calc]. Also U501 pins 33/34/35 = LED_DATA / GV14_EN / PRE_PUMP: a solder bridge puts an 800 kHz or pump signal on GV14_EN. Pin gap 0.37.
- Fixes, 0 parts:
  1. Firmware: when SNS_GV14 reads X2 low without a command, drive RST_SHUT high > 1 s: BQ SHUTDOWN drops REG1 and REG2 [ds SLUSE13B 12.6], which turns Q802 off. The ESP32 loses power too, but its pin held high for 1 s is enough: prove on the bench (RST_SHUT must not depend on the rail that is dropping).
  2. Bench: does `ALL_FETS_OFF` (0x0095) drive DDSG low? TRM Table 5-8 forbids 0x0093, 0x0094 and 0x0097 in DDSG/DCHG mode but not 0x0095. If yes, keep it asserted until the close sequence: that is a true two-key. Not checked by anyone yet.
  3. Layout: move GV14_EN ≥ 1 mm from IO0; put a spare or static pin either side of GPIO41.
- Chris must be able to say this sentence in an interview, so fix the wording in the spec and bench checks at least.

**L3. E1's claim "the BQ still opens the coil" under a +5 V overvoltage isn't supported: the ESP32 side touches the BQ through six bare wires.** [board][ds]
- +5V at 14.6 V → D302 → V_LDO ≈ 14.2 V on U303 (abs max 6 V [ds]). If U303 fails short, 3V3 and every ESP32 pin go to ≈ 14 V. BQ_SCLK, MOSI, CS, RST_SHUT, ALERT, MISO go **straight** from U501 to U401, no series resistor. BQ abs max on these pins VSS + 6 V [ds]. A dead BQ has an undefined DDSG. Then both gates may be high.
- Also: U301 EN is wired straight to BQ_REG1 (abs max 6 V [ds]). An internally shorted buck (the fault that starts this) can put VIN on REG1 as well. est.
- The trigger isn't only a shorted FET: the +5V sense is one 0.25 mm track and one 0.2 mm-class HotRod pad (U301.6, (240.48,148.03) → (243.2,156.6)). An open there may remove regulation (LMR60430 open-FB behaviour: not checked).
- Bench check I3 forces only 7.5–8 V, so it does not test the claim.
- Fix: 1 kΩ (already on the BOM) in SCLK, MOSI, CS, RST_SHUT, ALERT, MISO at the ESP32 end, and 10 k in series with EN (with R301 100 k: 3.0 V at EN, threshold 1.35 V [doc]). **+7 parts, 0 unique.** 8 mA per pin at 14 V [calc]; whether the BQ survives that is est., so use 4.7 k if SPI at ≤ 500 kHz allows. Or Chris accepts it in writing. Same for the charger relay (DCHG).

**L4. REG2 runs beside +5V in the one place both exist: 0.25 mm on B.Cu and 0.36 mm on F.Cu.** [board]
- B.Cu REG2 (139.28,129.62)–(139.28,132.0) against the +5V 0.8 mm trunk (140.02,126.44)–(140.02,131.14): gap 0.249, ≈ 6.5 mm parallel. F.Cu: REG2 (139.6–144.0,133.69) against +5V (141.72,132.84): gap 0.358.
- One bridge puts U802/U1002 back on +5V: exactly the E1 hole, and **silent**: nothing on the board or in the bench list reads REG2 in service. Not an uncommanded close by itself.
- Fix: move this REG2 piece ≥ 1 mm from +5V and add a DRU rule BQ_REG2–{+5V, +3V3, GV14_EN} ≥ 0.5 mm. Other REG2 neighbours: EN pad TP501 0.205, IO0 TP502 0.22, LED_EN 0.24, CHG_RLY_EN 0.26, MISO 0.22.
- Self-test, 0 parts: BQ turns REG2 off (REG12_CONTROL 0x0098), ESP32 sets GV14_EN with DDSG high and checks X2 stays high. Pulse short enough not to pick up (≤ 50 µs is already your plan).

**L5. The buck's inductor current goes through the board and back: SW uses two single vias and B.Cu, with a clear 1.5 mm path on F.Cu.** [board][ds]
- U301.3 → via (237.96,149.24) 0.8/0.4 → 5.9 mm of B.Cu 0.8 wide → via (235.67,152.39) → L301.1. No F.Cu copper joins C304.2/SW to L301.1.
- TI SNAS875E 8.4.1: "Keep the copper area connecting the SW pin to the inductor as short and wide as possible … total area minimized". Here it is ≈ 11 mm long, two layers, facing the inverter, over the +BATT plane. Two single vias carry 2.5–3 A peak: ≈ 80–95 A/mm² in a 25 µm barrel [calc]; ≈ +15–25 °C (est.). It will run; the EMI and the look won't pass a Tesla reviewer.
- The decoupling part of the loop is good: C301 1.9 mm from VIN, return 2.0 mm, all F.Cu.
- Fix: F.Cu 1.5–2 mm wide from (238.4,150.4) to L301.1 (237,152.0); only GND fill is in the way. Delete both vias and the B.Cu. Add 3–4 GND vias at U301.2's right end ((241.5,147.3) and (242.5,147.5) are the only two).

**L6. U.FL is at pack (19.6, 11.3). The spec says ≈ (60, 11) ⚠️ and H7's 127 mm run was computed from there.** [board] The run grows ≈ 40 mm to ≈ 168 (est.), and the harness table's 180 mm pigtail is left with ≈ 12 mm. Fix: main-battery updates spec §4, H7 and the CAD run; buy ≥ 250 mm. No board change.

### MINOR
| # | Finding | Evidence | Fix |
|---|---|---|---|
| m1 | `decap.py`'s RAILS list has **no BQ_REG2**, so "decap gate clean" never looked at the interlock rail. C415 is 5.5 mm straight, ≈ 8 mm of 0.2 track from U401.34; TI min 1 µF, 2.2 µF fitted | code, [board], [ds] | swap C415 and C414 positions (C414 is a 1 nF TS filter); add the rail to the gate |
| m2 | GND pads solid (full) to F.Cu and B.Cu pours, including J203.6, J202.5, J205, J208.2 and every 0603. J203.6 is the **only pack ground**, the worst pin for barrel fill or hand rework | fill 11.4 of 11.4 mm on F and B at J203.6 | thermal spokes 4 × 1.0 mm on PTH, 2–3 × 0.5 on 0603 (Chris: hand-serviceable) |
| m3 | B+ goes on an unfused-on-board 0.4 mm B.Cu tour of 37 mm beside the flex taps and NTC vias (0.21 mm from FLEX_NTC4 via (110.10,122.25), 0.21 from VC10) just to feed R1309 | [board] | feed R1309 from J206.1 (137.8,114.4) or from the BAT side |
| m4 | REG1 (BQ, abs max 6 V) is 0.21 mm from +BATT at D402.1 (124.56,107.25) and parallels +BATT 9.6 mm | [board] | ≥ 0.4 mm |
| m5 | RST_SHUT beside SCLK: 85.6 mm at **0.20 mm**, on B.Cu. RST_SHUT high resets the BQ digital logic at once [ds 12.6]. Coupled: ≈ 0.1 V driven, ≈ 0.45 V with the ESP32 hi-Z (est., Cm ≈ 2 pF): below threshold, but the wrong neighbour | [board] | swap with a static net; R409 at the BQ end is right |
| m6 | U501 fan-out: BQ_CS 7 vias, BQ_MOSI 4 | [board] | tidy; not a function problem |
| m7 | BQ_DCHG 0.15 mm track next to TS1 (22 mm at 0.21) and DFETOFF/TS (16 mm at 0.20) | [board] | spread; a short leaves DCHG at ≤ 1.8 V, below U1002's 2.0 V V_IH [calc], so safe |
| m8 | R1006/R1007 (179,126) and TH1301 (188,106.5) stand alone in the middle; D404/U1002/C411 references are far from their parts (C411 reads as J206's) | render | look only; C411 label |
| m9 | C1203, C1204, D1201 GND pads 2.5–3.7 mm from a via, U1101 side 2.5 | [board] | one via each |
| m10 | D301, D902 TVS on one 0.6/0.3 or 0.8/0.4 via each side | [board] | two vias each; 0 parts |
| m11 | J601 front is 0.55 mm inside the board edge (GCT "PCB Edge" at 100.55, edge at 100.0). Plug gap is ≥ 1.85 [ds], so it mates, 1.3 left | [board][ds] | move y −0.55 when touched |
| m12 | +BATT plane 0.89 mm from H202 and H204 hole walls (GND too). Posts stand on deck 2, whose other posts are nylon [doc]: floating. If any BMS post is ever grounded the 1 mm CHASSIS rule is broken | [board] | keep-out r 2.6 → 3.5 |
| m13 | No stack-up in the board file, so layer heights and inner copper are unstated; fab-notes still describe rev A (160 × 65, four deleted parts) | [board] | add the stack-up: 1 oz / 0.5 or 1 / 1 oz, prepreg |
| m14 | simplification/intent/interface still mix 174/170 parts, J209, TPS2116; `revB-review-brief` still says J210 and U302 hot loops | [doc] | refresh |

## 3. Interlock walk (GV14; the charger relay pair is the same with Q1001/U1001 and Q1002/U1002/DCHG)
Copper facts [board]: R801 100 k and R804 100 k pull-downs sit at U801 and U802, so a cut in the long trace fails off. DDSG 174.9 mm (45 F, 130 B, 4 vias); REG2 184.9 mm (100 F, 85 B, 4 vias); GV14_EN 75.4 mm all F.Cu.

| Single fault | Coil closes uncommanded? (BQ healthy, DDSG high) | Coil stays on when BQ trips? (ESP32 asking on) |
|---|---|---|
| Q801 D-S short | **Yes** | no |
| Q801 D-G short | **Yes** (gate rides X2; ≈ 2 V drop, coil ≈ 12 V > 8 V pick-up) [calc] | no. U801 takes up to 65 mA for the kick, 10 mA steady at B+ [calc] (limit ±20): U801 may die, but Q802 opens |
| Q801 gate open | possibly (floating) | no |
| Q802 D-S short | no | **Yes, until the ESP32 opens** |
| Q802 D-G short | no | **Yes, until the ESP32 opens**: U802 low can't pull the gate below V_th through 100 Ω while MID feeds it; ≈ 20 mA in U802 [calc]. REG2 is not reached (MID floats with Q801 off) ✓ |
| Q802 gate open | no (floats; R806 is on the far side of a broken gate joint) | possibly held on, until ESP32 |
| U801 stuck high | **Yes** | no |
| U802 stuck high | no | Yes, until the ESP32 |
| U801 or U802 unpowered, open VCC, stuck low | no | no (100 k) |
| +5 V to 14.6 V | **Possible** | claimed no; **not bounded** (L3) |
| REG2 lost, cut or shorted to GND | no | no: coil off |
| DDSG cut or stuck low | no | coil off |
| DDSG stuck high, or short to REG2/REG1/3V3 | no | Yes, until the ESP32 |
| REG2–+5V bridge (L4) | no | no, but restores the E1 common rail |
| DDSG–GV14_EN short | no physical neighbour, > 2 mm [board] | — |
| DDSG–DCHG (0.22 pads) or DDSG–RST_SHUT (0.20) bridge at U401 | no | DCHG: contention, not bounded; RST_SHUT (held low): fails off |
| GPIO41 stuck high, GV14_EN–IO0 bridge | **Yes** | no |
| X2–GND bridge or chafe | **Yes** | **Yes: nothing opens it** (L1) |
| MID–GND bridge | no | Yes, until the ESP32 |

Crosstalk: REG2 is a 2.2 µF rail; DDSG neighbours are VBUS (9.8 mm at 0.30), FLEX_NTC4 (13 mm), PACK (5.6 mm); a 14 V step on PACK couples ≈ 0.15 V (est.) against V_IH 2.0 V. Coil wiring: X2 is ≥ 10 mm from DDSG and REG2. Over the +BATT plane (64 mm) a 14.6 V hot-plug couples ≈ 5 V for ≈ 2 µs (est.) while REG2 is 0: harmless. **One cut** of DDSG or REG2 fails off. **One defect defeating both halves:** X2–GND (L1) and the +5 V path (L3) only.

## 4. In2 split and returns
Your own audit list is right, with one miss and one more: I re-derived it from the fills.
- B.Cu nets that cross a gap [board]: +3V3, +5V, VBUS, BQ_DDSG, PACK, PRE_EN1, SNS_GV14, FLEX_NTC4/5, BOARD_NTC, USB_CONN_D_N, REGIN, Q401-C, VC16, CELL4_TAP, **CC1, USB_ESD_D_P (0.7 mm of overlap near (211,111.5))**. No SPI, LED data or SW crosses. In1 GND is a single unbroken fill (12,860 mm², no tracks) [board]; F.Cu nets are fully referenced.
- Where the return goes: DDSG's 64 mm over +BATT returns through +BATT→C301–C303→GND and the B.Cu pour: slow, fine. Rails and NTCs: DC. VBUS: plug-in current, ≈ 15 µF, fine.
- USB: conn D+ 5.5 mm (F) vs D− 13.0 (B for 8.7, 2.1 mm over the finger). Total D− 21.1, D+ 15.4: skew 5.7 mm ≈ 35 ps against 83 ns bits. Accept. **The finger is not worth removing.**
- B+ finger 2.1 mm × ≈ 100 mm carries ≤ 0.2 A (relay coil and BQ): ≈ 50 mΩ, 10 mV (est.). ✓
- Coil return (5.2 A, 75 ms) stays at the right-hand end, 10–30 mm from J203.6; 4 GND vias ≤ 1.9 mm of Q802 sources [board]. m9 of pass 3 (J202.5 parallel path) is unchanged.

## 5. Currents
1 oz outer assumed; IPC-2221 external formula, so ΔT is est. 5.2 A is the 75 ms pick-up [ds 3.9 A, doc 5.2]; "continuous" = economiser stuck (5 A ATM won't open).

| Path | Width | J at 5.2 A | 75 ms adiabatic | 5.2 A continuous |
|---|---|---|---|---|
| X2 trunk 33 mm | 2.0 | 74 A/mm² | +2 K | +19 °C, 8 mΩ |
| GV14_MID | 1.4 | 106 | +4 K | +34 °C |
| **MID at Q801 pads** (302.52,122.75)–(302.52,121.42) | **0.8**, 1.3 long | 186 | +13 K | +84 °C formula; real far less (1.3 mm between two pours) |
| J203.2 / J204.1 into In2 | 4 spokes × 0.4, 0.5 oz | 186 total | +13 K | ≈ 1 mW per spoke: fine |
| J206.1 into In2 | 3 spokes | 0.16 A | – | – |
| LOAD+ (1.0 B.Cu, 59 mm) at 1.46 A (R911 misdriven 21 W) | 1.0 | 42 | – | +4 °C; trace isn't the limit: R911 is (5 W; 2 A fuse won't open) |
| Precharge Q902 → R911 | 0.6, one 0.6/0.3 via | 70 | – | +5 °C, via ≈ 1.5 A: fine est. |
| +5V LED trunk 2 A | 2.0, 2 vias each end | 29 | – | < 5 °C |
| +3V3 trunk | 1.0, 62 mm | – | – | ≈ 12 mV at 0.35 A |
- GV14_MID at 1.4 mm is fine. Widen the 0.8 neck to a filled pour over all three source pads: free.
- R911 to J204 body ≈ 4 mm; fine in service, untested at 21 W (firmware-only limit, pass 3).
- H201: copper-free r 4.50 on all four layers, CHASSIS–+BATT 1.23 (F), 1.25 (B) ≥ 1.0 ✓, CHASSIS–GND 0.50, SG1301 0.30 with no paste ✓ [board]. The pad reaches 0.31 mm from the CHASSIS pad to the board edge line? No: pad edge is 1.8 mm from both edges… the DRC-relevant figure is GND 0.30 to the edge.
