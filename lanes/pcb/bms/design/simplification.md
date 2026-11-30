# BMS simplification pass (2026-11-30, asked by main-battery and ops)

**Applied 2026-11-30** after main-battery agreed, except the dual gate buffers (datasheet not read: four SN74LV1T34 stay) and R502 (kept: the eFuse EN must not float before the ESP32 runs). Result: **174 fitted parts, 70 unique, 9 connectors** (my "202" counted C601/C602, which were DNP: 200 were fitted). J210 is replaced by plated hole H201 (M3 ring lug). Flex NTC 4/5 removal and connector merges: needs Chris, not done.

Original proposal follows. "Parts" = placed electrical parts (no test points, holes, fiducials, net-tie SG1301). Courtyard areas are measured on the rev B copy. DigiKey prices stay out of the repo, so cost is a class: L = small passive or transistor, M = IC, relay or diode, H = connector plus harness or module. A money total needs a re-quote; baseline is rev A, NextPCB firm quote 787.70 USD for 5 assembled + shipping (fab-notes.md).

## 0. After review pass 3 (2026-11-30)
**170 fitted, 65 unique, 9 connectors.** Cut R417, R504, R701, R702, D1202; merged values (R302, R1311, C503, C901/902, C308, C310 reuse existing parts); added C415 (REG2). Rejected: R1008 15 k -> 18 k (AC_SENSE reaches 1.2 V, above the 1.1 V range). E1: the BQ-side gate buffers (U802, U1002) run from BQ REG2 (5 V), and the BQ FET is now the lower one in both stacks, so a shorted gate-drain never reaches REG2. A +5V clamp was checked and rejected: SMAJ5.0A, 14.6 V source, about 0.26 Ω loop ⚠️ est., 8.6 V at 30 A (7.0 V abs max on the LV1T34), and a 5 A ATM takes about 30 ms ⚠️ est. at 30 A, about 7 J, so the TVS dies first. Residual: a +5V overvoltage may turn the ESP32-side FET on, but then the BQ still opens the coil on any protection. Chris: USB powers the board; all five flex NTCs stay. `LDO input worst case`: 3.9 V at a compliant 4.40 V sink (reviewer), not 4.25.

## 1. Table
| Function | Parts (refs) | Count | Cost | What else could do it | Verdict |
|---|---|---|---|---|---|
| Cell monitor, balancing, protection, wake | sheet 4 less U402/C415 | 37 | M | Nothing; BQ is the safety part | **Keep** |
| BQ MISO buffer | U402, C415 | 2 | M | BQ `MISO` drive set to REG1 (3.3 V) in OTP (B9 already mandatory). Until then the ESP32 writes blind: a 1.8 V reply is below its 2.48 V V_IH (B11's losing option) | **Cut**, if the first blind write works on the bench ⚠️ |
| 3V3 / 5 V rails | U301, U303, L301, C301-C306, C310, C311, R301, R302, D301 | 14 | M | BQ REG1/REG2 cannot carry 350 mA; shunt and LEDs need 5 V, ESP32 needs 3.3 V | **Keep** |
| USB/buck mux | U302, R303, R304, R305, C307, C309, C312 | 7 | M | Two SS14 (already in the BOM) as a diode OR into the LDO. Worst case 4.75 − 0.45 = 4.3 V in, LDO needs ≈ 3.8 V. Reverse leak onto +5V on USB power ⚠️ measure. R306/C308 stay | **Merge: −7 +2** |
| USB bench port | J601, U601, R601-R604, C603 | 7 | L+M | Native USB already: no CP chip, no auto-reset parts. Chris asked for USB-C | **Keep** |
| USB edge caps | C601, C602 | 2 | L | Full speed over a few mm; Espressif shows them as a tuning option ⚠️ confirm in the HW guidelines | **Cut** (leave pads out) |
| ESP32 + EN/BOOT | U501, C501-C503, R503, R504 | 6 | H | — | **Keep** |
| Status LED and UART pads | D501, R505, R506, R507 | 4 | L | USB console and the LED board; IO0/EN/GND pads stay. intent §8 calls the LED optional | **Cut** |
| Shunt SPI | U701, C701, C702, R701-R706 | 9 | M | — (5 V levels, TXU0304 needed) | **Keep** |
| Shunt overcurrent flag | R707, R708 | 2 | L | SPI polling is slower; the BQ has no shunt input, so this is the only fast OC line. Polarity unknown ⚠️ | **Keep** (safety rule) |
| GV14 driver, ESP32 AND BQ (e) | Q801, Q802, U801, U802, C801, C802, R801-R806, D801 | 13 | M | Two series FETs are the cheapest interlock that survives one shorted FET. One FET behind one logic gate: fewer parts, but one short defeats both. 3.3 V gate drive: FET is specified at 4.5 V. The FETs need ≥ 100 V (X2 reaches B+ + 55 V) | **Keep FETs**; buffers see next row |
| Gate buffers | U801, U802, U1001, U1002 + 4 × 100 n | 8 | M | Two dual buffers with one cap each, paired **by source** (A: the two ESP32 signals; B: the two BQ signals), so one failed chip cannot turn on either output. Candidate Nexperia 74HCT2G34GV (6-TSOP, Active at DigiKey) ⚠️ datasheet not read yet (Nexperia's site refused an automated download, 2026-11-30) (25 mA from the relay node, 2.9 V DDSG as high, 100 Ω gates) | **Merge: −4** |
| GV14 self-test | Q803, D802, R807 | 3 | L | LOAD+ stays charged after precharge, so it cannot show one stuck FET | **Keep** (Chris: self-test) |
| Precharge (d) | Q901-Q904, R901-R911, C901-C904, D901, D902 (less sense parts) | 21 | M+H | Inverter (400 W) input capacitors would hit the GV14 contacts: needed (power-train.md §9). Two P-FETs: Chris B3; pump time limit: B10. BQ PDSG pin checked: it cannot be re-triggered, because TI forbids DSG_PDSG_OFF() when DDSG is used as DDSG (TRM line for 0x0093), and it sinks only 30 µA | **Keep** |
| Precharge self-test | Q905, D903, R912, R913, R501 | 5 | L | Turn on one channel at a time: LOAD+ (BQ PACK) must stay put. A rise means the other FET is shorted. Only valid with LOAD+ low; R912's bleed also goes: check Q901 hot leakage (15 µA) into LOAD+ ⚠️ | **Cut** |
| Charger relay driver | Q1001, Q1002, R1001-R1004, D1001 | 7 | L | — | **Keep** |
| Charger relay self-test | Q1003, D1002, R1005 | 3 | L | AC_SENSE only shows it with AC absent, and testing by closing would back-feed the charger | **Keep** |
| AC sense (b) | R1006-R1008, C1003, 1 wire | 4 | L | Relay feedback: closed relay reads B+, not AC. Shunt sign / AFE: only after closing. Polling by closing costs relay cycles (once a minute = 100 k in 70 days) and inrushes the charger's output capacitors | **Keep** |
| Inverter remote | K1101, Q1101, Q1102, J207 | 4 | M+H | GV14 open also stops it, but it is the 2.75 V step of the UV ladder, and Chris specified the latching relay | **Keep** |
| Its pulls | R1101, R1102, R1103 | 3 | L | DMN61D8L draws up to 90 µA gate current at 5 V (internal gate-source network; the FET is off with a floating gate ⚠️ confirm figure); INV_STATE uses the ESP32 pull-up | **Cut** |
| LED eFuse + data | U1201, U1202, C1201-C1205, R1201, R1203, R1204, D1201, D1202 | 12 | M | Rail must be off when dark (≈ 0.2 A idle from 309 pixels ⚠️) and a short must not brown out 3V3. Buffer sits on the switched rail, so it cannot join the duals | **Keep** |
| LED pulls | R1202, R502 | 2 | L | GPIO39 pull-up (MTCK, 45 k) and GPIO45 weak pull-down at reset; firmware then drives it | **Cut** |
| Box/board thermistor (a) | J209, R1307, R1308, C1304 + R1302; or TH1301, R1301, C1301 | 5 + 3 | H | One is enough. TH1301 now sits at the cool top edge under the lid (hottest air): use it for the thermostat with an offset; R1302 (series for off-board leads) goes too | **Cut J209** (J9 lead goes); TH1301 stays. ⚠️ offset to bench |
| Flex NTC 4, 5 | R1303-R1306, C1302, C1303 | 6 | L | BQ reads NTC 1-3. Dropping 4 and 5 saves 6 parts and 2 flex lines but leaves fewer measured cells | **Keep** unless main-battery says 3 are enough |
| IMD divider (c) | R1309-R1312, C1305 | 5 | L | Two 2.2 M in series so one short does not tie chassis to B+ | **Keep** |
| Chassis connector (c) | J210 + lead + ring | 1 | H | One **plated M3 hole** as chassis contact, if a post is metal and bonded to the chassis. Other three holes stay unplated. Same weakness as the wire: an open reads as healthy ⚠️. Clearance 1 mm to +BATT on every layer | **Cut**, if main-battery confirms the bond |
| J201 flex (h) | J201 | 1 | H | Sensing on board would bring 5 cell taps and NTCs by discrete wires: more connectors | **Keep** |
| Connectors J202, J203, J204, J205, J206, J207, J208 | 7 | 7 | H | One per destination (Chris) | **Keep**; merges below |

Two checks I rejected on the way: fewer parts by moving the relay's ESP32 FET to 3.3 V drive (the upper FET loses its gate margin), and a single quad buffer (one chip could turn both FETs of a pair on).

## 2. Connector merges (all need Chris: one connector per destination)
| Merge | Saves | Problem |
|---|---|---|
| J208 button into J207's shell as 2x2 | 1 | Both rear/lid leads? J207 runs to the inverter, J208 to the lid: one plug, two directions |
| CHASSIS into J206 pin 2/4/6 | 1 | J206 goes to the charger relay (other side); only if the chassis hole is refused |

## 3. Before and after (if every "Cut" and "Merge" is accepted)
| | Rev A | Rev B now | After |
|---|---|---|---|
| Placed parts | 201 | 202 | ~~169~~ **170** |
| Unique part numbers | 78 | 78 | ~~71~~ **65** |
| Connectors incl. USB and flex | 10 | 11 | **9** |
| Sum of part courtyards | 4149 mm² | 4385 mm² | ≈ **3970 mm²** |
| Board | 160 x 65 | 213.4 x 65 | 213.4 x 65 or less (below) |
| Cost | 787.70 USD (5, assembled, NextPCB) | not quoted | re-quote; fewer ICs, two fewer Mini-Fit headers and leads |

Unique drops TPS2116, 301 k, 0R, 10 p, LED, 470R, 499R, 22 k; adds one dual buffer.

## 4. Minimum outline
By area alone 150 x 65 holds it at about the density of rev A (40 %). Not placed, so treat it as an estimate ⚠️. What sets 213.4 is the posts and the J203/J204 spots (pack x 84-108), not parts. Any shrink moves J203, J204 and J205 inward and re-runs the placement.

## 5. Risks I would keep in view
- Cutting the mid-node bleed and the MISO buffer lean on bench checks.
- The cuts remove 33 parts. The spare GPIO list grows by SNS_PRE, BOX_NTC_ADC and the UART pins.

## 6. Dual gate buffer audit (2026-11-30): not adopted
DigiKey search: only Nexperia parts fit (74HCT2G34GV, 74AHCT2G125DP/DC, Active); no Texas Instruments part was found under the names tried (SN74LV2T34, SN74AHCT2G125). Nexperia's site refuses automated downloads and the second search found no other readable copy, so input thresholds, drive and injected current stay unchecked. A part that can turn on the contactor is not chosen on an unread datasheet: the four audited SN74LV1T34 stay (4 parts, 2 of them capacitors). Revisit if someone supplies the PDF.

## 7. Preliminary rev B quote (NextPCB, 2026-11-30, 5 assembled, black, ENIG, USD, before shipping, duty and tax)
Unrouted placed copy; nothing added to the cart. Final quote after routing.

| | Rev A | Rev B, preliminary |
|---|---|---|
| Boards | 202.66 | 124.04 |
| Parts | 322.94 (77 of 77 matched) | 311.99 (70 of 70 matched) |
| Assembly | 462.10 | 456.31 |
| Subtotal | 987.70 | 892.34 |
| After the 200 promo | **787.70** | **692.34** |

Board options for rev B: TG150, 1 oz outer, 0.5 oz inner, 6/6 mil, 0.2 mm drill, tented, ENIG 1 u". Rev A's exact options were not recorded, so most of the 78.62 board difference may be options, not the design. With these same options 160 x 65 costs 119.79 and 213.4 x 65 costs 124.04: the longer board costs 4.25. The simplification itself saves about 17 (parts 10.95, assembly 5.79).
