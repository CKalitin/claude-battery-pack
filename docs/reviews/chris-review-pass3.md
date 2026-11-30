# Design review, pass 3 (2026-11-30, main-battery-review)

Basis: git 7100e64 (BMS rev B schematic, 174 parts) and iteration 3 CAD (87fa1ee … 5eeb243). Read-only. No CAD builds, FE or Blender.
- Netlist and ERC re-exported by me with kicad-cli into /tmp; only small ngspice runs. `[ds]` = I read it in the maker's datasheet, `[calc]`, `[sim]`, `[dxf]`, `[code]`, "est." = my estimate.
- The lead was rebuilding while I read. `clearance.txt` and `assembly-check.txt` (17:14) predate the J9/J210/H201 change (5eeb243, 17:20) and `tower17.py` changed after that. **They do not certify the current model.** `harness17_ties.json` was deleted in the tree mid-run, so ties are read from HEAD.
- No render was newer than 17:30 UTC when I finished. **Looks: NOT CHECKED.**
- I ran `git pull` at the start (no-op: the clone was already level with origin). Nothing else in the repo was touched.

## 1. Verdict
- **Schematic: do not route yet, but it is close.** 0 blockers, 4 majors, all fixable with ≤ 3 part changes. The simplification is real: 174 fitted, 70 unique, 9 connectors re-counted ✓. ERC 0 errors, 1 warning ✓.
- **GV14 interlock does not survive any single failure**: both gate buffers share one +5 V rail with nothing limiting it (E1).
- **Mechanics: not orderable.** Two blockers in the power joints, both old and both invisible to every script: the carriage bolts don't fit round holes (M1), and the real SB175 busbar contact doesn't seat on a Ø6.6 hole (M2). Same pattern as pass 2: the checks test the model, not the part.
- The real GV14 is now modelled right. I checked it on the drawing, not on the assert.

## 2. Findings, ranked

### BLOCKERS
**M1. Five carriage bolts can't seat: every "square hole" is a circle.** [dxf][code]
- README step 1 says "carriage bolts into the two flange square holes". DXFs: `bus_pack_neg` node A = circle Ø8.6; `bus_pack_pos` 5191 = circle Ø9.8; `g10_bay` + bars: node B Ø8.6, 2151 Ø9.8, foot Ø6.4. No square anywhere; the CAD cuts cylinders.
- DIN 603 necks (from memory, est.): M6 6.48, M8 8.58, M10 10.58 square, so 9.2 / 12.1 / 15.0 across corners. None enters its hole; the head stands off by the neck (≈ 4–6 mm) and spins. The nuts are tightened from above with the heads unreachable.
- An M10 thread (major Ø up to 9.97) does not pass Ø9.8 either; the model draws Ø9.5. Ø9.8 only suits 3/8-16. "M10" vs 3/8": pick one.
- A square hole alone isn't enough: the M8 neck (> 3.175) would poke out of the 1/8" flange into the shunt's round hole, and the joint would clamp on the neck.
- Fix options, in order: (a) press-in busbar studs (PEM HFHB type, est.: check stock and SCS insertion); (b) hex-head bolts with the head trapped by a tab or slotted G10 keeper; (c) square hole in copper + G10 only where both layers total more than the neck. Then model head, neck and hole from the standard and add a hole-vs-fastener table to `flats17.py`.

**M2. The SB175 busbar contact doesn't fit its hole, and its stud is 25.4 mm, not 13.4.** [ds: Anderson SB175 sheet p. 78, Farnell 2892209]
- Sheet: Ø≈8.1 (scaled, est.) knurled neck, **4.57 mm long**, between the 12.7 mm body and the ¼-20 thread; 25.4 mm from body to stud end. Bars and plate are Ø6.6.
- As drawn, the body sits 4.57 mm above the copper on the knurl: contact ring ≈ 17 mm² (est.) → ≈ 10 A/mm² at 175 A, 29 A/mm² at 500 A, and the mating face is 4.6 mm high (lid face 3.5 → 8.1).
- Fix: Ø8.2–8.4 through copper **and** plate (neck 4.57 > 3.175 copper). Then model the 25.4 stud: tip z 227.6, 6.0 mm over deck 1 (fits, but not in the model). Get Anderson's 180BBS drawing; my Ø is scaled.
- Related: UL rating wire-to-busbar is **200 A**, not 280 A (that is wire-to-wire). Fine for 175 A; the 500 A / 30 s burst through this connector has no datasheet support here.

### MAJORS (electrical)
**E1. One failure beats the GV14 interlock: +5 V overvoltage.** [netlist][ds]
- U801 (DDSG) and U802 (ESP32) share VCC = +5V. U301 high-side short puts 14.6 V on both (SN74LV1T34 VCC abs max 7.0 V), on TLV1117LV (6 V) and so the ESP32. Both gates can go high together; same for the charger relay pair (U1001/U1002). Nothing on +5V limits it.
- Phase-3 note n4 accepted the missing overvoltage protection as "common practice" and didn't connect it to the interlock. Dual buffers "paired by source" keep the same hole.
- Cheapest fix, 1 part: TVS/zener crowbar on +5V (e.g. SMAJ5.0A). It fails short and opens the 5 A B+ fuse, **which also feeds coil X1**, so it is fail-safe. ⚠️ its clamp (≈ 9 V at full current) exceeds 7 V for the ms before the fuse opens: check against the fuse curve. Otherwise Chris accepts it in writing.
- All other single faults hold: Q801 or Q802 D-S short, either buffer stuck, DDSG stuck, GPIO41 stuck, D801 short (coil can't close), 5 V lost (100 k to GND), GND. Q801 **drain-to-gate** short: 14.6 V through R802 1 k into U801's output ≈ 9–14 mA (limit ±20) ✓ steady, but the next turn-off (≈ 70 V) kills U801; U802/Q802 still opens. In shutdown that fault feeds 9–14 mA into +5V and drains the pack.
- The BQ side is only a real second path once DDSG is in OTP (B9). Before OTP it is hi-Z → off ✓.

**E2. USB hot plug now rings straight into the LDO input.** [sim]
- The TPS2116 soft-started C310; now C310 (22 µF) is charged through D303 directly and acts as a peak-hold. Damper R306 + C308 is smaller than the cap it must damp. V_LDO peak, 5.25 V source (abs max 6.0, rec. 5.5):

| Cable L / R | V_LDO, as drawn (C310 eff. 16 µF) | C310 → 1 µF, C308 → 22 µF, R306 1 Ω |
|---|---|---|
| 1 µH / 0.2 Ω | 5.18 | 4.99 |
| 1 µH / 0.1 Ω | **5.96** | 5.12–5.19 |
| 2 µH / 0.2 Ω | **5.80** | 5.0–5.1 |
| 4 µH / 0.2 Ω | **6.49** | 5.1–5.7 |

- Also 22 + 4.7 µF on VBUS > USB's 10 µF inrush limit, and 10–15 A peaks through the diode in the model. VBUS itself reaches ≈ 6.1–6.9 V in the marked rows (model: C308 eff. 3.2 µF, SS14 R_S 90 mΩ, ideal source step, so real sources are softer).
- Fix: bulk cap on +5V/LDO output side, small (≈ 1 µF, TI minimum ✓) cap at VIN, big cap in the damper leg: 0 extra parts. Or delete VBUS power (cut 1). bench check 5 says "not simulated": it is now; don't leave it to the bench.

**E3. BQ MISO blind write is missing a mandatory step.** [ds SLUSE13B §14.3]
- "After this bit has been modified, it is necessary to send SWAP_TO_SPI() or SWAP_COMM_MODE()". Bench check 1 says write, then read back. Without 0x7C35 the pin stays at 1.8 V (V_IH 2.475 V) and the check fails for the wrong reason. ⚠️ Also unconfirmed: whether a reset applies the OTP value of MISO_REG1 without it. Bench it.
- With that step the cut is sound: writes need no reply, the CRC'd checksum/length write can be repeated, HFO wake ≤ 50 µs.
- Keep R415 (pull-down) until proven, then the ESP32's internal one does it.
- Before OTP every power-up needs the blind path, so the RAM trial must include a cold start.

**E4. Nothing identifies a lost chassis reference, and one screw now carries it.** [netlist]
- Open CHASSIS reads r₀ = 0.3125 = healthy. True before too (J210), but a vibration-loosened M3 on a plastic-post-backed board through FR4, with a ring lug and powder-coated far end, is the weaker joint. Mapping it as a "service check" means an insulation monitor with a silent failure.
- Fix without parts: use the AC the converters already couple into the chassis (Y-caps). Firmware: no 60 Hz on IMD_ADC while charging = open lead. ⚠️ C1305 100 n with ≈ 190 k (τ ≈ 19 ms) attenuates 60 Hz ≈ 7×: check it is still visible. Otherwise one GPIO + 10 M self-test resistor to CHASSIS (1 part).
- H201 itself: OK. Plated, net CHASSIS, 1.0 mm DRU to +BATT, post on G10 (insulated). Use a serrated washer, keep mask off the pad both sides, and key the ring so it can't rotate onto J201. DRU gap must include the ring lug and barrel, not just the pad (ring barrel points −x: good).
- SG1301 (0.3 mm gap) sits CHASSIS–GND: intended; keep it away from H201's torque.

### MAJORS (mechanics)
**M3. No ATM fuse holder is held, and the B+ one now floats 2.1 mm above the contactor.** [code] Box z 310.8–321.2, flange top 308.67. It hangs between a 56 mm and a 60 mm 18 AWG lead; no tie in the HEAD tie list. It is the unfused side of B+. Pass-2 #4 still open. Fix: hole pair in deck 2 or on the bay plate + 1 tie, or a heat-shrunk inline fuse.
**M4. N11 not fixed: 17 of 27 runs still bend under 3 × OD.** [calc from harness17_paths.json] LED 0.8, A2 0.8, LOAD+ b 0.9, P2 1.2, P1b 1.3, A1 1.6, P1a 1.6, P3 1.6, P4 1.9. All five 10 AWG and both mains cables. The README now admits it; "add slack on the bench" is not a design. B+ (6.1) is the only real improvement.
**M5. Highest part is now 0.7 mm under the lid, not 1.0** (tie on the LED lead z 337.0). [clearance.txt] pass-2 N6 got worse; README and spec still say 336.7 / 1.0. Move that tie below the connector tops (0 parts).
**M6. G10 sits inside the clamp of every pack-current joint** (contactor studs, SB175, node B, 2151, foot: nut or head → G10 → copper). [code] GV14 M8 at 10 N·m ≈ 6 kN → ≈ 37 MPa on G10 (est.): strength is fine, relaxation isn't addressed anywhere (grep: nothing on creep in contactor-mounting). Write it up; a conical washer per joint or copper to the nut is the standard answer.

### MINORS
| # | Finding | Evidence |
|---|---|---|
| m1 | GV14 ears end at x 155.95 vs the 156 rule: 0.05 mm, part tolerance ±0.5 | calc from p. 3 |
| m2 | Wide barrier base modelled 4.7 mm past the seat; drawing ≈ 7.5 (scaled). Ends 1.1 mm under the plate, inside the 34 × 8 slot and 1.6 from the nuts: no clash, but not the part | ds |
| m3 | Nut reach: 15.7 (scaled ≈ 15.9) − 3.18 − 3.18 − 8 = **1.4 mm**, ≈ 1 pitch; G10 ±10 % and ±0.5 can take 0.8 of it | calc |
| m4 | `clearance_v17` asserts compare the model with the same hand-typed dict it is built from. The eight numbers are right (I read them), but the check can't catch a typo or a missing feature (it missed m2) | code |
| m5 | Rail T2 pad: washer r ≈ 9 vs 8.2 to the bar edge: overhang ≈ 0.8 | ds scaled |
| m6 | M3 × 22 is not a common stock length; engagement 2.0 mm of 3.175 | calc |
| m7 | A4 rod + all-metal locknut: galling risk; say "zinc steel nut or anti-seize" | est. |
| m8 | LOAD+ has no bleed now: ≤ 15 µA hot leak (15 µA is at −40 V, 70 °C) can float an unloaded SB175 to ≈ B+. Harmless energy, but a meter reads 13 V on an "off" pack. Self-test is valid only with LOAD+ low | ds, sch |
| m9 | J202-5 (shunt GND = the bar) parallels the 294 mm GND lead: about half of the 5.2 A pick-up (≈ 2 A, est.) flows through Tesla's GND pin for 75 ms. Pass 2 counted only the flex. If J203-6 opens it carries everything. Also n13 (flex pins 6/12 bonded to cell 1−?) still open: if bonded, FH12 contacts (0.5 A) are in that path too | netlist, tesla-shunt.md |
| m10 | SS14 D302 in the normal path costs ≈ 0.4 V × 0.1–0.35 A: nothing. Fine | ds fig. 3 |
| m11 | J204 / J207 / J208 are the same 2×1. Only CN301's plug in J204 is harmful (B+ on the inverter's remote pins); button in J204 + GV14 closed shorts B+ through both FETs until the 5 A fuse opens. Distance prevents both (J204 is ≥ 130 mm from J207/J208) but the 150 mm lid loop on the button is long: label, and say so in harnesses.md | netlist |
| m12 | +5V to the shunt (J202-1) is unfused (n5); still true | netlist |
| m13 | `tie_` still skipped by the assembly sweep (N13) | code |

## 3. Your six questions
| # | Answer |
|---|---|
| 1 Schottky OR | **Dropout: safe.** 4.75 − 0.50 (SS14 max at 1 A) = 4.25 V ✓; but a USB sink must work at ≈ 4.40 V: 3.90–3.98 V in. LDO needs 3.3 + 0.25 (700 mV max at 1 A × 0.35) = 3.55 → **≥ 0.35 V headroom at 350 mA, 0.25 at 500 mA**. Heat ≤ 0.5 W. **Reverse leak onto +5V: safe.** SS14 at 5 V (12 % V_R): ≈ 2–3 µA at 25 °C, ≈ 0.1 mA at 75 °C (fig. 4 typ.), into the shunt module, 5 LV1T34, U1201, and U301's body diode to B+. Can't power outputs. **Rating: not safe at hot plug (E2).** V_IN 5.5 rec / 6 abs vs 5.25 + ring |
| 2 Bleed | Safe for the function. LOAD+ rises ≈ 3 mV/s on 4.7 mF at 15 µA, and the test sees a step through 10 Ω (τ ≈ 47 ms): discriminates. m8 is the cost. Lost: "Q901 open" vs "Q902 open" can't be told apart; fine |
| 3 MISO | Safe with SWAP_TO_SPI (E3) |
| 4 H201 | Safe mechanically; E4 |
| 5 GV14 | Every FET, buffer, GPIO, DDSG fault: yes. +5 V overvoltage: **no** (E1). ESP32 hang with GV14_EN high: BQ still opens (OTP) ✓ |
| 6 Mis-mate | J203/J206 populate opposite rows (2,4,6 vs 1,3,5): swap connects nothing. Elegant, better than B18 describes. J202, J205, J201 unique. m11 is what's left |

Also checked OK: GPIO46/42/41/21/47/48 power-up (no glitch listed, Table 2-2); GPIO45 low; AC_SENSE 1.02 V; IMD 0.456 V; U301 EN 3.3 V vs 1.35; BQ VC/CP1/FUSE/LD/SRP ties; GV14 V_DS ≤ 80 of 100 V; precharge pump "software toggle only" rule is written down (but firmware is the only thing enforcing it: 14.6²/10 = **21 W** in a 5 W part if someone uses LEDC).

## 4. Part count per function (my count from the netlist)
| Function | Parts | Minimum I'd defend | Note |
|---|---|---|---|
| BQ + filters + wake + supply (sheet 4) | 39 | 35 | −D404, R419, R415, R417 |
| 5 V buck | 11 (U301, L301, C301–306, R301, R302, D301) | 11 | + crowbar (E1) |
| 3V3 + OR | 7 (U303, C310, C311, D302, D303, R306, C308) | 4 (U303, C310, C311, D302→0 Ω if no VBUS: 3) | cut 1 |
| USB | 7 | 6 | −C603 with cut 1 |
| ESP32 | 7 (incl. LED_EN R502) | 6 | −R504 |
| Shunt SPI + OC | 11 | 9 | −R702, R701 |
| GV14 drive / self-test | 13 / 3 | 11 / 3 | dual buffers |
| Precharge | 21 (incl. D902) | 21 | two FETs + hardware limit; fair |
| Charger relay drive / self-test / AC sense | 11 / 3 / 4 = 18 | 16 | dual buffers (with GV14: −4 total) |
| Inverter remote | 3 | 3 | excellent |
| LED | 12 | 11 | −D1202 |
| NTC 4, 5 / board NTC / IMD | 6 / 3 / 5 | 0 / 3 / 5 | Chris |
| Connectors (J201–J208) + J601 | 8 (+1 in USB) | 8 | |
| **Total** | **174 fitted, 70 unique, 9 connectors** | ≈ 152 / ≈ 61 | +1 for E1 |

simplification.md's header says 174 but its §3 table still says 169 / ≈ 71.

## 5. Next cuts, ranked
| # | Cut | Saves | Trade |
|---|---|---|---|
| 1 | **USB doesn't power the board** (data only; VBUS pin open): D302, D303, R306, C308, C603 | 5 parts, 1 unique; E2, the back-feed and check 4–6 all vanish | Flash only with pack or 12 V bench on J3 (OTP step 2 already uses the bench; `TP_REGIN` covers a dead REG1). Chris asked for "plug in USB-C to flash": needs him |
| 2 | Flex NTC 4, 5 | 6 parts, 2 ADC pins, 2 flex lines | Chris: 3 cell temperatures on 8 cells |
| 3 | Four LV1T34 → two dual buffers, paired by source | 4 (2 IC + 2 C) | read the Nexperia sheet; does **not** fix E1 |
| 4 | Button read by the BQ (TS2 as ADCIN over SPI) | D404, R419, 1 GPIO | ⚠️ TS2 Config 0x92FE; must still float for SHUTDOWN; bench |
| 5 | R702 (tie OE to 3V3), R701 (TXU has 5 MΩ pull-down), R415, R417, R504 (ESP32 internals) | 5 | NSS low in reset is harmless (SCK low). Prove R415 after E3 |
| 6 | D1202 (TSD05C): LED lead never leaves the box | 1, 1 unique | none |
| 7 | Value merges: R302 33.2k → 33k (1.006 MHz), R1008 15k → 18k (1.2 V), R1311 1.8M → 2.2M (r₀ 0.353: 0.103 from the nearest cell node vs 0.0625 now, so better), C502 10 µ → 22 µ, C503 1 µ 25 V → the 1 µ 50 V, GRM 1 n → CC 1 n ⚠️ C0G→X7R, R1002 10k 0805 → check | 0 parts, ≈ 6 unique | trivial. Pure Origins-of-Efficiency |
| 8 | Chassis ring lead → 30 mm to an inverter-case screw (FG) instead of 96 mm to the rear wall | ≈ 65 mm | inverter FG must be bonded by its own path |
| 9 | Mechanics: pass-2 cuts 4–9 still stand (pack pins past the inverter −5 mm lid is the best) | | |

Keep: both GV14 FETs, precharge pair, self-test senses, AC sense, USB ESD, TXU0304, K1101.

## 6. Pass-2 status
| # | Status | Evidence |
|---|---|---|
| N1 contactor | **Fixed.** od 59.9, 55.7, 72.5, 80.5, 68.3, 5.8, 12.7, 26.7 all match p. 3; ears on A1–A2; coil leads face (+x, −y) derived by handedness ✓; rail/in-bar webs 3.9 / 3.7; m1–m5 | ds p. 3, code |
| N2 G10 | **Fixed** (.125 in stock, live) | bom.md |
| N3 tie holes | **Fixed**; web gate added. Deck 2 least web 1.60 = rule 1.6, zero margin, and the gate skips shell, tray, rails, pack busbars and strap | dxf, code |
| N4 SB175 | **Claim fixed**, numbers correct (111 N / 667 N ✓ on Anderson's sheet). The contact itself is wrong: M2. Lid-hole 1 mm clearance vs a stack of rail + deck + standoff + plate isn't toleranced | ds |
| N5 rear nuts | **Fixed** 1.0 mm past a 6.0 mm lock nut, 2.85 float; m7 | code |
| N6 lid | **Worse**: 0.7 mm | clearance.txt |
| N7 board corner | Not changed; their reply (right-angle plugs push in plane) is fair → MINOR. 39 Hz stays | |
| N8 trim | **Redesigned** (follows the corner); look NOT CHECKED | code |
| N9 fan | **Fixed** Ø2.5, ×22; m6 | dxf |
| N10 in-bar | **Fixed** (126 wide side, 3.7 web) | code |
| N11 wires | **Not fixed** 18 → 17 of 27 | M4 |
| N12 GND | Accepted in spec; m9 adds a path nobody counted | |
| N13 ties | Not done | m13 |
| Pass-1 #2 − strap | **Answered by a hand bound** (431 N < 700 N). Uses a 40.8 free height vs 47.6 joggle in the DFM report (conservative) and assumes 2.85 mm travel goes into 2 poles equally: fine | neg_strap_growth.txt |

## 7. What would embarrass us at Tesla
1. "Square holes" that are round (M1): the first bolt picked up stops the build.
2. A 175 A contact standing on its knurl (M2).
3. "Two independent channels" with one unprotected supply (E1).
4. A silent insulation monitor (E4).
5. 17 of 27 wires under 3 × OD, fuse holders hanging.
6. Checks that read their own inputs (m4); outputs older than the model.

**Show:** the J203/J206 opposite-row keying, three-part zero-hold inverter remote, the simplification table with losing options, the contactor fix done from the drawing.

## 8. Claims still false or stale
| Where | Claim | Reality |
|---|---|---|
| README step 1 (v17), v16 README | square holes | circles (M1) |
| README Checks | highest part 336.7, 1.0 mm | 337.0, 0.7 |
| README SB175 face | 3.5 mm above the lid | needs M2's neck in the hole; else 8.1 |
| README step 14 | "J2–J10", NTC | J9 and J210 gone |
| README Packing table | box 336.9 | 338.7 |
| clearance.txt / assembly-check.txt | current | predate 5eeb243 |
| simplification.md §3 | 169 / ≈ 71 | 174 / 70 |
| simplification.md | 4.25 V worst | 3.9 V at a compliant 4.40 V sink |
| parts/README.md | TPS2116, six LV1T34, 22 k bleed, 3 senses, Micro-Fit J2–J6 | all gone |
| parts/bq76952.md §3, §8 | MISO through LV1T34 | removed |
| parts/self-test.md | SNS_PRE, 22 k bleed, USB_ST | removed |
| intent.md §3, §6 | 140 × 65, J3 1×4, J9, TPS2116 | rev B |
| bench-checks 1 | "write then read back" | needs SWAP_TO_SPI (E3) |
| gates/phase3 n4 | accepted | interlock effect not considered (E1) |
| harnesses.md line 69, 90 | J210, J3-4 | H201 |
| spec §3 | fan "7.95 mm past", rear inner −163.95 | 9.75, −165.75 |
| tower17 comments | "inner face −163.95" | −165.75 |

**Not judged:** looks (no new renders); layout (unrouted); firmware; Anderson's 180BBS drawing (site served HTML, so the Ø8.1 is scaled); Würth LED V_IH (download failed; if 5 V TTL-compatible, U1202 + C1205 + R1203 could go); DIN 603 and ISO 7042 numbers from memory.
