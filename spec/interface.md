# Interface spec: shared numbers (owner: main-battery)

Single source of truth for numbers that more than one lane uses. Only `main-battery` edits this file. Others file `spec/requests/<lane>-<name>.md` and message `main-battery`. ⚠️ marks unconfirmed values. Started 2026-11-27 from v16.3 + D39 (option D).

## 1. Pack
| Item | Value | Ref |
|---|---|---|
| Cells | 8 × EVE LF105, **4S2P**, 12.8 V nominal, 210 Ah, 2.69 kWh | cells.md |
| Voltage window | 10.0–14.6 V; charge CV **14.2 V**, 2-stage, charge inhibit < 2 ℃ | v14-baseline |
| UV ladder (per cell) | 2.90 V for 5 s: inverter off (remote) first, then GV14 open (firmware) → 2.80 BQ UV (hardware backstop) → 2.60 BQ SHUTDOWN. The 2.75 inverter step was a v14 leftover (agreed with firmware, 2026-12-03) | v14-baseline, firmware 2026-12-03 |
| DC out | SB175 on the lid, designed for **175 A** continuous; plan on about **140 A** continuous until the temperature run has measured more (calculated: the fan may stand still when the inverter sleeps); burst **≤ 300 A / 30 s** (Chris, MB-21, 3 Dec: "Decision: A"; off in the first firmware release, until the temperature run sizes it) (was "500 A / 30 s": the 250 A MRBF opens in ~10 s nominal at 500 A. **Corrected 24 Dec: a 30 s carry is not guaranteed at 300 A.** Blue Sea 5189 curve: at 135 % = 338 A the fast edge is about 5 s, typical about 500 s; the curve ends there, so 120 % = 300 A for 30 s is likely, not guaranteed); firmware-limited to min(EVE rev E Tables 12–13, fuse curve) | D37 |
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
| Inverter / pack fan | 80 × 80 × 15 mm 12 V (Same Sky CFM-8015CF-130-301, bought with cable C09), centre y 0, z 270, x −165.75…−150.75, in line with charger and inverter (Chris, 2026-12-01, MB-15); on the inverter's CN100 ⚠️ (12 V, 0.4 A max); 4 fan screws from outside |
| Pack fan | **none** (NF-A14 dropped) ⚠️ pending the cooling re-run | converters.md §4 |

## 3. Envelope
| Item | Value | Ref |
|---|---|---|
| Footprint for everything above the cells | **x ±156, y ±79** (module incl. end plates, 312 × 158) | owner-req §3 |
| Box (v17 as built) | Inside **341.2 × 170.8**, lid inside **z 337.7**; outer 352.0 × 190 × 410.5 incl. feet (19.7 L inside vs 25.2). Rear plate inner face x −163.95, front x 173.0 | versions/v17-option-d/README.md |
| Footprint exceptions | Front zone 17 mm (LED board, 3 mm gap, diffuser, LED/PE leads); rear-wall 40 mm fan (7.95 mm past) + fan screws + chassis lug (rear plate sits 7.95 mm behind the footprint because the rod ends stand 6 mm proud); lid-mounted parts, the antenna on top included (MB-53). No converter, copper or board outside | D41, clearance_v17 |
| Lid inside | **z 337.7** (was 333) (can tops z 200.41 since D47); z 335 if the shunt pigtail plugs straight into J2 | converters.md §3; harnesses.md H1 |
| Deck 1 / deck 2 tops | z 221.6 / 276.3 | converter_packing.py |
| Power-bay strip | y −79…−20, the full length, open to the lid (fuse lift-out) | converters.md §3 |

## 4. BMS board (pcb lane)
**Scope (Chris, 2026-11-27):**
- AFE **BQ7695204PFBR** (BQ76952 silicon, SPI + CRC, REG1 3.3 V at boot): 5 flex taps, balancing, protection; 3 NTCs on the BQ (FLEX_NTC1-3), FLEX_NTC4 and 5 (ESP32 IO6, IO7) and one board NTC, TH1301 (ESP32 IO8), on ESP32 ADCs (netlist of rev B, 2026-12-01; no separate box NTC part);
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
- **box-air NTC**: this is BOARD_NTC, TH1301 on the ESP32 (U501.12), for the charge-pause thermostat.

No power current on the board. The CAN transceiver and the pack-fan header are dropped.

| Item | Value | Ref |
|---|---|---|
| Size | **Rev B: 213.4 × 65 × 1.6 mm, 4 layers, corners r 1.5** (2026-11-30, board is the bridge, review pass 1). Rev A was 160 × 65 on a G10 bridge (tag bms-revA, held) | spec/requests/main-battery-bms-revB.md |
| Position | x −105…+108.4, y −20…+45, flat over the inverter. The +x edge is 0.7 mm inside the 5191 main-fuse lift-out (x 109.1) | tower17.py BMS |
| Height | Underside z 321.3, top 322.9; THT tails (2.76; the Keystone 3517 fuse-clip legs 3.6 if measured from the board underside ⚠️, 7.4 mm to the inverter case) clear the inverter case by 8.2 mm (≥ 7 rule, no insulating sheet); **from 24 Dec: all tails cut to 0.7 mm max at home (solder included), inverter on 3.0 mm spacers, 7.3 mm to its cover**; mated Mini-Fit top z 336.7, **1.0 mm under the lid** (inside z 337.7) | tower17.py |
| Mounting | 4 × M3 at (−100, −16.5), (105, 7), (−100, 40), (105, 40) on 45 mm hex posts from deck 2; heads ≤ 6.8 mm, no washers at x 105. No bridge, no standoffs. 39 Hz first mode (pcb hand calc) | tower17.py |
| Plug room | ≈ 14 mm past each edge on −x, ±y. **No connector on +x** (at plug height the outlet body starts at x 126, y 23…61, the inlet at x 131, y ±13.5 (9.5 mm between them); 5191 fuse lift-out from x 109.1, y 20.9…43.9; overall envelopes 115.5 / 120.5 are flanges above the lid; 2026-12-01). SB175 limits −y headers to x ≤ −66 or ≥ 2 | pcb / main-battery 2026-11-30 |
| Connectors | **One per destination**, **Molex Mini-Fit Jr 5569 right-angle, tin, with pegs**; cables 5557 receptacles + **tin** crimps 39-00-0038 (18–24 AWG); never mix gold and tin. J1 stays the Hirose FH12-12S-0.5SH(55) flex FPC; J10 USB-C GCT USB4105-GF-A (bench only, lid off). Pin maps in spec/requests/pcb-bms-minifit.md; **J2 (J202) order, netlist 066c80a9 = Chris 2026-11-30:** (1 +5V, 2 NC, 3 MISO, 4 SCK, 5 GND, 6 NSS, 7 MOSI, 8 OC) | pcb B13/B14 |
| Connector positions (rev B, pcb v1; **locked 2026-12-01 for the J205 move**: J201, J202, J203, J204, J206, J207, J208 as below, all Mini-Fit Jr, Chris on PCB-15 "ALL MINIFIT. Look, you'll need to reroute the board, and that's fine") | −x: J1 y 24.5 (centre), J8 button 2×1 y 4.25…10.75. −y: J2 shunt 2×4 −85.1…−66.0; **J5 LED 2×2 97.6…108.3 (front), J3 power 2×3 82.5…97.4, J4 GV14 2×1 14.8…21.3; LOCKED 2026-12-01, layout A (Chris, PCB-15 "Decision: A"; main-battery full run CLEAN, tag v17-layoutA-clean)**; B+ routed 113 mm, W3 (2026-12-03, agreed with pcb): **unfused conductor = wire crimp to crimp + board copper ≤ 178 mm** (housing and ring tongue are not wire). B+ ordered **162 −0/+5 mating face to ring-hole centre**: W3 at max 174.7 ≤ 178; pcb min-length need 160.6 (2 B+, 4 LOAD+, 6 GND; 1/3/5 open). +y: J6 2×3 −70.45…−55.55, J7 CN301 −48.25…−41.75, J10 USB-C x ≈ 5. U.FL (19.6, 11.3) (pcb, board 24a82849; H7 coax ≈ 168 mm, buy ≥ 250 mm pigtail) | pcb 2026-11-30 |
| Antenna | **On top of the lid** (Chris, 24 Dec 2026, MB-53; was on the rear plate): Abracon PRO-EX-348 stub (Ø12 × 28 mm, straight up; PCB-36, 2026-12-19) on an RP-SMA bulkhead jack in the **lid** at (x 56, y −47), pigtail Linx CSI-RGFB-300-UFFR (U.FL to RP-SMA, 1.13 mm coax, 300 mm: route 285 + 15 rigid tail, slack coiled under the jack). The jack sits in 2 Keystone 7687 nylon shoulder washers: the coax shield is BMS GND = pack−, and the chassis floats (IMD). Coax route: harness17 H7 | tower17 ant_parts; harness17 |
| Taps | B+ = in-bar after the main fuse, before the GV14; LOAD+ = 2151 inverter-fuse stud. 18 AWG. **B+ fuse 5 A and LOAD+ fuse 2 A are on the BMS board since 2026-12-01** (Schurter SPT 5 × 20 in Keystone 3517 clips, F201 / F202; Chris: nothing on the wire); 5 A because the GV14 pick-up is 3.9 A for 75 ms, 2 A against the 1.46 A precharge peak. Plain 18 AWG, ≤ 178 mm unfused | signal-wiring.md §3b–3d; pcb 2026-11-27 |
| IMD chassis reference | One 22 AWG lead from **H201** (plated M3 hole (−100, −16.5), ring lug) to the first ring on the **rear-plate −y S-M3-0 bond nut** (y −49, z 324; D58, docs/harnesses.md H2b; was an M4 ring under the −y top screw until 2026-12-04) | harnesses.md H2b |

### 4b. Electrical simplification, accepted 2026-11-30 (lanes/pcb/bms/design/simplification.md)
As built (pcb, ERC 0): **174 fitted parts (was 200), 70 unique (was 78), 9 connectors (was 11)**; the 4 gate buffers and R502 stay. J209 cut (provisional, Chris's call; TH1301 serves), J210 cut (plated M3 hole at (−100, −16.5) + ring lug on the same 22 AWG chassis lead). Not cut: 5 flex NTCs (Chris, 2026-11-30: keep all five), USB power for flashing (Chris, 2026-11-30), AC sense, two-FET GV14 interlock, USB-C. Routing waits for the schematic review.

### 4a. BMS interface lock (2026-11-30, before simplification and routing)
Dimensions, mounting and connector spots above are **locked**; simplification may only shrink the board or drop a connector, and then main-battery moves the posts. Connector spots minimise the wire runs (model lengths, connector to device end, mm; total 1,649 mm + 3 × 40 mm fuse holders = 1,769 mm; iteration 1 (rev A spots) was 2,101 mm for the same runs):

| Connector | Wire run [mm] | Note |
|---|---|---|
| J1 (flex) | — | flex, not wire |
| J2 shunt | 93 | 8 cores |
| J3 B+ | 116 | + 40 mm holder |
| J3 LOAD+ | 120 | + 40 mm holder |
| J3 GND | 294 | the long one: node A is at the far end; a GND tap nearer would shorten it |
| J4 GV14 | 159 | 380 mm flying leads |
| J5 LED | 196 | LED header at y −60 |
| J6 relay 86/85 | 102 |  |
| J6-5 AC sense | 88 | + 40 mm holder |
| J7 CN301 | 108 |  |
| J8 button | 94 | +150 lid loop |
| Chassis (H201 plated hole) | 96 | M3 ring lug |
| USB | — | bench only |
| U.FL antenna | 127 |  |

**Longest runs and why they stay:** GND (J3-6) needs pack-side node A at the −x end while B+ is at +x; moving it to its own plug would lose the return path when J2 is unplugged (pcb). Candidates to cut: put the AC-sense fuse/holder out (H5), drop J9, or move J3 to the −x end if the 5191 tap moves.

## 5. Front LED board (pcb lane; NextPCB sponsored)
| Item | Value | Ref |
|---|---|---|
| Pixels | **309 lit pixels** (v17 as built), 21 cols on the front checkerboard ((k+j) even; pitch 7.78125 mm; "WE WILL WIN" dark) | tower17 |
| Front holes and charge row (MB-57, Chris 2026-12-24: "Option A, dots gap filled"; MB-34: "I want all 600 LEDs") | **618 round Ø4.8 holes, 617 with an LED** (spec/c2_front_nodes.json). The top row, k 33 (z 296.78), is 21 holes, one over each of its LEDs, chain indices 0–20: firmware shows the charge there (`"use": "charge_slot"` in the JSON is the old name for this row). Node (32, 1), y −70.03, z 289.0, is a hole **without an LED**: LED-board J1 pin 1 is 1.2 mm from it. The 155.6 × 3.2 slot of 4 Dec is gone | tower17 front_holes; features17 |
| LED board outline (v17) | y ±80, z 36…300.9, back face x 165.9 (LED_SO 10 since review pass 7); header centre y −72.96 (Mini-Fit Jr 2×2, 13.8 deep, body y −77.85…−68.15). No antenna here (MB-53: it is on the lid) | tower17 |
| LEDs | 5 V addressable RGB 2020, one per lit pixel: **617 × OPSCO SK6805-EC20** (LED REV C as ordered; replaces the Inolux IN-PI20TAT5R5G5B, same lands and pins). Idle with the rail on **0.6 A, 3.1 W** (2021 datasheet, 1 mA each) or 0.3 A, 1.5 W (2025 datasheet, 0.5 mA). Full white without the cap 617 × 16 mA = 9.9 A, 49 W, calculated: far over the eFuse, which stops at 2.4–2.8 A. Dark at power-up, no blue flash, by the datasheets ⚠️ to confirm on the bench | firmware 2026-12-24; both datasheets re-read by main-battery |
| Power | Firmware cap **≤ 5 W typical, ≤ 10 W peak** idle included (full white ≈ 49 W is not allowed; front = no air exit since 2026-12-01, cooling marginal). LED rail switched fully off by a load switch on the BMS when the display is off | converters.md §4; pcb |
| Stack | Front plate (5052 .125 Matte Black, 618 Ø4.8, MB-57) → 2.0 mm → white acrylic diffuser 3.0 mm (**no air holes since 2026-12-01**, MB-13; **no fuse window** since LED REV C puts F1 on the back, MB-34) → **3 mm gap** (spacers on the 4 M3 standoffs) ⚠️ tentative until a mock-up → LED board 1.6 mm (LEDs on its front face) → standoffs to the module front end plate. **Standoff holes (y, z): (±46.69, 102.25) and (±46.69, 164.5)**, moved 2026-11-30 (were ±46.69/102.25 and −62.25, 46.69/180.06) | pcb 2026-11-27; D47 |
| Rod-end keep-out (LED board back) | y ±72, z 51.3 and 142.3: B.Cu copper and via pads ≥ 6.0 mm from the rod centre (7.05 preferred; 6.0 allowed where routing needs it, MB-34 2026-12-04), no copper inside 3.5 mm. Basis: M6 nyloc corner r 5.77, its top ≈ 4.0 mm from the board; rod tip (r 3.0) 2.5 mm from the board (tower17 rods()); rods float (no potential) | D53; spec/requests/pcb-led-nohole.md |
| LED board back: F1 + buck reserve (REV C) | F1 Bel 0680H (2410) on the back at y −72.96, z 277.9, 2.54 high; buck reserve y −70…−45, z 255…275 (not used: Chris picked no power-hardware change in PCB-23, 2026-12-04; stays empty). Both checked clear of every model part (≥ 3 mm reserve, ≥ 1 mm F1), 2026-12-04. Nothing of main-battery's may enter them | pcb 2026-12-04; MB-34 |
| Link | J5 (5V, DATA, GND) from the BMS | §4 |
| Display | Digits on the 15.6 mm lit lattice + full-height SOC fill bar | pcb |
