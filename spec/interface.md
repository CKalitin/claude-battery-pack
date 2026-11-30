# Interface spec: shared numbers (owner: main-battery)

Single source of truth for numbers that more than one lane uses. Only `main-battery` edits this file. Others file `spec/requests/<lane>-<name>.md` and message `main-battery`. ⚠️ marks unconfirmed values. Started 2026-11-27 from v16.3 + D39 (option D).

## 1. Pack
| Item | Value | Ref |
|---|---|---|
| Cells | 8 × EVE LF105, **4S2P**, 12.8 V nominal, 210 Ah, 2.69 kWh | cells.md |
| Voltage window | 10.0–14.6 V; charge CV **14.2 V**, 2-stage, charge inhibit < 2 ℃ | v14-baseline |
| UV ladder (per cell) | 2.90 firmware off → 2.80 BQ UV → 2.75 inverter off (firmware, via remote) → 2.60 BQ SHUTDOWN | v14-baseline |
| DC out | SB175 on the lid, **175 A** continuous; hardware 500 A / 30 s, firmware-limited to EVE rev E Tables 12–13 | D37 |
| Main fuse | MRBF 250 A in Blue Sea 5191 | power-train.md |
| Branch fuses | MRBF on Blue Sea 2151: inverter **50 A**, charger **30 A** | converters.md §4 |
| Contactor | Gigavac GV141BAX (GV14): round body Ø59.9, 55.7 to the stud seat, M8 studs 26.7 apart; coil 12 V, 3.9 A pick-up ⚠️, 0.23 A hold (2.8 W) | Sensata GV14 datasheet; converters.md §4b |
| Shunt | Tesla 1016792-00-C, low side; board ground at node A | tesla-shunt.md |

## 2. Converters (D39, 2026-11-27)
| Item | Value | Ref |
|---|---|---|
| Charger | MEAN WELL **NPB-360-12TB**: 20 A, CV set to 14.2 V by VR, 2-stage by DIP. **No remote, no CAN** | converters.md |
| Charger stop | **TE V23134-B1052-C642** N.O. relay (Mini ISO F4, bracket, 12 V 90 Ω coil, 1.6–2.4 W, operate 7.2 V) in the charger + lead, next to the charger TB. BMS drives the coil (low side + flyback diode); closes only after the GV14 is closed and AC is present; opens on cold (< 2 ℃), full, fault, or box air over the thermostat limit (cooling decision pending) | converters.md §4a |
| Inverter | MEAN WELL **NTS-400P-112**: 400 W, 120 V 60 Hz, power-saving DIP SW4 on; remote off = dry contact on CN301 (relay or PhotoMOS) | NTS-400P-SPEC 2026-03-26 |
| Inverter fan | Sunon MF40201VX-1000U-G99, 40 × 40 × 20, 10.8 CFM, intake **screwed flat onto the rear plate** (x −163.95…−143.95, Chris 2026-11-28, D41a), 58 mm from the inverter DC face; on the inverter's own CN100 (not a BMS output). Fan inlet holes: open item (as drawn Ø4.8 → 4.8 CFM) | D41a; README cooling |
| Pack fan | **none** (NF-A14 dropped) ⚠️ pending the cooling re-run | converters.md §4 |

## 3. Envelope
| Item | Value | Ref |
|---|---|---|
| Footprint for everything above the cells | **x ±156, y ±79** (module incl. end plates, 312 × 158) | owner-req §3 |
| Box (v17 as built) | Inside **336.9 × 170.8**, lid inside **z 333**; outer 348.1 × 190 × 405.8 incl. feet (19.2 L inside vs 25.2). Rear plate inner face x −163.95, front x 173.0 | versions/v17-option-d/README.md |
| Footprint exceptions | Front zone 17 mm (LED board, 3 mm gap, diffuser, light pipe, antenna, LED/coax/PE leads); rear-wall 40 mm fan (7.95 mm past) + fan screws + chassis lug (rear plate sits 7.95 mm behind the footprint because the rod ends stand 6 mm proud); lid-mounted parts. No converter, copper or board outside | D41, clearance_v17 |
| Lid inside | **z 333** (can tops z 200.41 since D47); z 335 if the shunt pigtail plugs straight into J2 | converters.md §3; harnesses.md H1 |
| Deck 1 / deck 2 tops | z 221.6 / 276.3 | converter_packing.py |
| Power-bay strip | y −79…−20, the full length, open to the lid (fuse lift-out) | converters.md §3 |

## 4. BMS board (pcb lane)
**Scope (Chris, 2026-11-27):**
- AFE **BQ7695204PFBR** (BQ76952 silicon, SPI + CRC, REG1 3.3 V at boot): 5 flex taps, balancing, protection; 4 NTCs on the BQ, flex NTC 5 + board NTC + box NTC on ESP32 ADCs;
- **ESP32-S3-WROOM-1U-N8** (18 × 19.2 mm ⚠️; N8R2 out of stock, no PSRAM needed) with Wi-Fi;
- Tesla shunt SPI (**TXU0304**: 3 out + 1 in, TI SCES935A; was TXU0104, corrected by pcb 2026-11-27; 5 V supply);
- GV14 coil driver, enabled by ESP32 **AND** BQ in hardware;
- precharge switch = **2 P-MOSFETs in series, same orientation** (either one alone blocks B+ → LOAD+; the body diodes can pass LOAD+ → B+ through the 10 Ω, < ≈ 1 A, only with a welded charger relay and the GV14 open: accepted), replacing the G6S relay (Chris to pcb, 2026-11-27) + **Vishay AC05 10 Ω 5 W cemented wirewound (AC05000001009JAC00), axial, through-hole on the BMS board, no heatsink** between the B+ and LOAD+ taps (power-train.md §9);
- inverter remote off;
- charger-relay coil driver;
- 2 A fused pack tap → 5 V buck → 3.3 V, SHUTDOWN ≈ 7 µA, UV latch;
- IMD divider;
- lid button and LED-board link;
- **AC-present sense**: one wire from the charger side of the charger relay to a divider into an ESP32 ADC (the NPB-360 has no AC-OK signal);
- **box-air NTC** on an ESP32 ADC (all BQ76952 thermistor pins are used), for the charge-pause thermostat.

No power current on the board. The CAN transceiver and the pack-fan header are dropped.

| Item | Value | Ref |
|---|---|---|
| Size | **160 × 65 × 1.6 mm, 4 layers, x −105…+55 (provisional, pcb 2026-11-30)**; before that 140 × 65 (was 95 × 55; grown for Mini-Fit Jr headers, Chris 2026-11-29: "mini fits for everything, debate increasing space with main battery agent"). Placed by pcb at 47 % occupancy; 130 × 65 was too congested | spec/requests/pcb-bms-minifit.md (2026-11-29, accepted) |
| Position | x −105…+35, y −20…+45, flat over the inverter. Envelope main-battery gave: x −105…+80, y −20…+45 | same |
| Height | Board underside z 315.5, top z 317.1; mated Mini-Fit top z 330.9 (13.8 mm, Molex 55690002-SD), **2.1 mm under the lid** (z 333, unchanged). No bottom parts; THT tails ≤ 2.76 mm, in relief slots cut through the bridge | same |
| Mounting | 4 × M3 at (−100, −15), (30, −15), (−100, 40), (30, 40) on **1 mm standoffs** (was 3 mm) on a **G10 .125 bridge** (SCS, x −112…108, y −21…48, + ear to y −22.5) spanning the inverter. The bridge stands on 4 M3 posts on deck 2 beyond the inverter's ends ((−109, −19), (−109, 40), (105, −12), (105, 40)). ⚠️ The bridge must be .125: a .187 bridge raises the board 1.6 mm and leaves 0.5 mm under the lid. Nothing touches the NTS-400P | tower17.py |
| Plug room | Mated plug + straight wire ≈ 14 mm past each edge (5557 receptacle envelope ⚠️). Limits: +y ≤ 45 (lid's inner facet drops from y ≈ 68 with F 15); −y ≥ −20 with −y headers only at x < −62 (SB175 at x −59.8…−4.2, y ≤ −34.3; H2 B+ bundle at y −24); +x ≤ 80 (lid inlet/outlet from x 112.5) | main-battery 2026-11-29 |
| Connectors | **One per destination**, **Molex Mini-Fit Jr 5569 right-angle, tin, with pegs**; cables 5557 receptacles + **tin** crimps 39-00-0038 (18–24 AWG); never mix gold and tin. J1 stays the Hirose FH12-12S-0.5SH(55) flex FPC; J10 USB-C GCT USB4105-GF-A (bench only, lid off). Pin maps in spec/requests/pcb-bms-minifit.md; **J2 pin order ⚠️ Chris to confirm** (1 +5V, 2 NSS, 3 SCK, 4 MOSI, 5 GND, 6 MISO, 7 OC, 8 spare) | pcb B13/B14 |
| Connector positions (courtyards, pcb placement 2026-11-29) | −x: J1 y 18.4…30.6, J2 2×4 (39-30-0080) y −10.0…9.0. −y: J3 2×2 (B+, LOAD+, node A, CHASSIS) x −78.3…−67.7. +x: J4 2×1 GV14 y 21.8…28.3, J5 2×2 LED y −3.3…7.3. +y: J6 2×3 0039300060 (1 = 86, 3 = 85, 5 = AC_SENSE, rest spare; keyed vs J3/J5) x −73.5…−58.6, J7 2×1 CN301 x −57.3…−50.8, J8 2×1 button x −48.3…−41.8, J9 2×1 box NTC x −39.3…−32.8, J10 USB-C x −26.4…−15.6. Taps: B+ (143, −10), LOAD+ (71, −45), node A (−134, −59). Right-angle headers mate horizontally: a recorded exception to W4 (plugs drop in from above with the lid off, then slide sideways) | tower17.py BMS_J |
| Antenna | U.FL coax from the WROOM-1U to a flex antenna behind the clear acrylic light-pipe slot in the front plate, as in v16; ≈ 150–200 mm coax ⚠️. The lid and shell are aluminium, so a PCB antenna under the lid won't radiate | signal-wiring.md |
| Taps | B+ = in-bar after the main fuse, before the GV14; LOAD+ = 2151 inverter-fuse stud. 18 AWG. **B+ fuse 5 A ATM** (was 2 A: the GV14's 3.9 A, 75 ms pick-up is 195 % of a 2 A fuse; 5 A still protects 18 AWG). LOAD+ fuse 2 A ATM (precharge peak 1.46 A) | signal-wiring.md §3b–3d; pcb 2026-11-27 |
| IMD chassis reference | The BMS board sits on the G10 bridge, so no mounting hole reaches chassis metal. Instead, one 22 AWG lead from J3-4 to an M4 ring under the **rear-plate −y top screw** (z 312.35; D44). Replaces v16's plated mounting hole (Chris OK'd, 2026-11-27) | harnesses.md H2b |

## 5. Front LED board (pcb lane; NextPCB sponsored)
| Item | Value | Ref |
|---|---|---|
| Pixels | **309 lit pixels** (v17 as built), 21 cols on the front checkerboard ((k+j) even; pitch 7.78125 mm; "WE WILL WIN" dark) | tower17 |
| LED board outline (v17) | y ±80, z 36…300.9, back face x 162.9; header top at y −60; antenna y −40…0 | tower17 |
| LEDs | 5 V addressable RGB 2020, one per lit pixel: Würth WL-ICLED 1312020030000 (alt. Inolux IN-PI20TAT5R5G5B) ⚠️ audit pending | pcb 2026-11-27 |
| Power | Firmware cap **≤ 5 W typical, ≤ 10 W peak** (full white ≈ 86 W is not allowed; front = air exit, cooling marginal). LED rail switched fully off by a load switch on the BMS when the display is off | converters.md §4; pcb |
| Stack | Front plate (6061 .125, Ø4.8) → 2.5 mm → white acrylic diffuser 3.0 mm (Ø6 air holes) → **3 mm gap** (spacers on the 4 M3 standoffs) ⚠️ tentative until a mock-up → LED board 1.6 mm (LEDs on its front face) → standoffs to the module front end plate. **Standoff holes (y, z): (±46.69, 102.25) and (±46.69, 164.5)**, moved 2026-11-30 (were ±46.69/102.25 and −62.25, 46.69/180.06) | pcb 2026-11-27; D47 |
| Link | J5 (5V, DATA, GND) from the BMS | §4 |
| Display | Digits on the 15.6 mm lit lattice + full-height SOC fill bar | pcb |
