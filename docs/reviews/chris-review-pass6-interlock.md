# Design review, pass 6: interlock re-check of BMS rev B (2026-11-30, main-battery-review-interlock)

Basis: `lanes/pcb/bms/hw/bms.kicad_pcb` md5 **e08fe8f23c23934da648efad0b4db9ad** (verified, start and end). Compared with the pass 4 board (24a82849, taken from git). Own netlist, DRC, ERC exports (kicad-cli 10.0.8) and own copper measurement (shapely on refilled zones). Read-only; all trial edits were in a scratch copy.
Labels: **[board]** verified on board/netlist, **[ds]** read in the maker's datasheet, **[doc]** repo says so, **[calc]**, **est.**, **not checked**. KiCad mm.

## 1. Verdict: OK FOR FAB QUOTE AFTER NAMED EDITS
A quote can go out now: none of the edits changes price, outline, stack-up or parts. **Release the fab files only after F1-F3.**

| # | Must change before fab | Where | Edit (tried in scratch) |
|---|---|---|---|
| **F1** MAJOR | **X2 is 0.50 mm from LOAD+ (D902.1).** L1 fixed the X2 pours only; pads kept the 0.5 class gap. Already there in pass 4, missed there | X2 2.0 trunk (295.8-298.4, 130.8) vs D902.1 (298.0, 132.3) | X2 corners (298.4,130.8) -> (298.85,130.35), (295.8,130.8) -> (295.95,130.35), (294.2,132.4) -> (294.2,132.1); the three segments between (302.2,127.0) and (294.2,132.1) 1.4 wide (as MID). Add DRU X2-LOAD_P >= 1.0 |
| **F2** MINOR, but the change isn't on the board | **Thermal spokes on GND (pass 4 m2) are not there.** F.Cu and B.Cu GND zones are `connect_pads yes` (solid); sync.py set THERMAL and a later `finish.py:344`/`dogbone.py:241` style SetPadConnection(FULL) reset it (which script: est.). J203.6 contact 11.1 of 11.1 mm on F and B. Declared shortfall (j) therefore understates: every GND pad is solid, not only J202.5 | whole board | set THERMAL on the two zones again, refill. |
| **F3** MINOR | REG1 at J206.1 0.316 mm, see (a) | (133.95,114.65)-(137.45,111.15) | move the F.Cu end (137.45,111.15) to (136.9,111.15): gap 0.586 |

F1 + F2 + F3 together in scratch, refilled DRC: 0 errors, 0 unconnected, 2 connection_width warnings on the GND F.Cu zone (0.122 against 0.2: a sliver; look at it or raise zone min width).

**Why F1 matters.** Contactor open: LOAD+ is a load, not a rail. X2-LOAD+ bridge puts the coil in series with the pack's load, and neither FET is in that path. A load of about 2 ohm gives the coil 8.3 V (cold, 2.65 ohm) to 8.8 V (25 C, 3.08 ohm) at 14.6 V against 8 V max pick-up [calc, coil figures doc]; a big input capacitor does the same for a short time (NTS-400P capacitance not checked). When it closes, LOAD+ = B+, the coil loses its voltage and drops out: chatter into the inverter, **no precharge, and BQ, ESP32 and fuse can't stop it**. It needs a load attached and a bridge, so it is below X2-GND (L1) in risk, but it has the same shape. 0.5 is also under the 0.6 mm pass 4 used for X2 (51-100 V, from memory, est.). D902.1 is a soldered SMA pad. Add this row to the single-fault table and bench-checks.

## 2. Interlock netlist (item 1)
| Check | Result |
|---|---|
| U802.5, U1002.5 | /BQ_REG2 only; net = C415, C802, C1002, U401.34, U802.5, U1002.5 [board] |
| U801.5, U1001.5 | +5V [board] |
| GV14_EN | U501.34, R801, U801.2; U801.4 -> R802 1 k -> Q801.4 (upper, D = X2, S = MID) [board] |
| BQ_DDSG | U401.32, R804, U802.2; U802.4 -> R805 100 R -> Q802.4 (lower, D = MID, S = GND) [board] |
| Relay pair | CHG_RLY_EN -> U1001 -> Q1001 (upper, D = X); DCHG -> U1002 -> Q1002 (lower, S = GND) [board] |
| Series R | R508 SCLK, R509 MOSI, R510 CS, R511 RST_SHUT, R512 ALERT, R513 MISO, all 1 k; each net has only U501 on one side and U401 (+ pull) on the other. R307 10 k REG1 -> U301.9, R301 100 k to GND [board] |
| Position | R508-R513 at 2.8-3.1 mm of track from U501; R307 4.1 mm of EN net to U301 [board] |
| SPI margin | Pins need t_SU/t_HI 50 ns, SCK period >= 500 ns, t_V <= 235 ns, t_R/t_F 30 ns "up to 25 pF" [ds SLUSE13B 7.30]. 1 k x 15-25 pF (est.) = 33-55 ns 10-90 [calc]. Fine at <= 1 MHz; **not at 2 MHz** (235 ns + RC + ESP32 set-up in a 250 ns half period). Edge slower than 30 ns: if that limit applies to the host's edges, it's marginal at any clock (TI doesn't say which side). Bench line: run <= 500 kHz, look at SCLK at U401.26 |
| RST_SHUT level | 3.3 x 100/101 = 3.27 V [calc] OK. EN: 3.0 V, threshold 1.35 V [doc]; OK |
| U501.36 (GPIO44) PRE_PUMP | U501.36, R909 1 k -> C903 10 n -> D901 -> C904 100 n -> R907 -> Q904 [board]. **No DC path**: a static or boot level puts at most about 0.25 V on the reservoir against ~0.8 V (doc's 0.25 agrees with my charge sum). GPIO44 is U0RXD, ROM reads it. Channel 2 alone can't conduct anyway: Q901 in series needs PRE_EN1 [board] |
| U501.37 (GPIO43) LED_DATA | ROM log at reset goes into U1202, whose rail is LED_5V_SW (off) [board]; harmless |
| **PRE_PUMP and LED_DATA are adjacent** (pins 36/37, pad gap 0.37, track-to-pad 0.202 at (220.5,137.3), < 1 mm long) | a bridge makes the ROM log or LED stream pump channel 2. Only PRE_EN1 is left, so B10's hardware time limit is gone, silently. Not an energising single fault. Accept; self-test: PRE_PUMP-static P1..P4 while LED data runs. Two free pins flank GV14_EN (33, 35) as L2 asked |
| pin 40/43 doc | esp32-pinmap says weak pull-down for 43/44 in one row and pull-up in another; harmless, fix text. Not checked in the ESP32 sheet |

**New finding, N1 (MINOR, L3 remainder): a seventh path from the ESP32 to the BQ.** BUTTON: U501.20 -> D404 (BAS116, anode BUTTON) -> TS2 (U401.22) **with no resistor** [board]. If the ESP32 sits at about 14 V, TS2 gets about 13.3 V, over VREG18 + 0.3 V as thermistor pin, VSS + 6 V otherwise [ds]. L3 listed six wires and the seven new resistors miss this one. E1 under +5 V overvoltage is already "NOT BOUNDED" in bench-checks, so it isn't a blocker; **say "seven lines" there, and next rev add 10 k between U501.20 and D404 (+1 part, 0 unique)**. R416 (CS to 3V3, 100 k) and the NTC ADCs (no BQ pin) are fine [board].

**Docs:** gv14-driver.md section 5 still draws Q_BQ as the upper FET, both buffers on 5 V and section 7 "one FET shorted: the other opens". Stale against E1; refresh.

## 3. Clearances measured (item 2) [board]
| Pair | Min gap | Want | |
|---|---|---|---|
| X2 to GND pour | **1.25** F, B, In1 | 1.25 | OK |
| X2 to GND pad/via/track | 1.45 via (293.2,138.95); 1.8 R803.2; 2.1 track | 1.25 | OK |
| X2 to +BATT | 1.25 In2 plane; **1.55** D301.1; 1.80 J204 pad-pad | 1.25 | OK |
| X2 to LOAD+ | **0.50** D902.1 (F1); then 1.10 track (295.2,134.9), 1.11 J204.2 B | none was set | **F1** |
| X2 end | ends at Q801 pads and R807.1 (299.2,127.5) by a 0.5 mm, 1.3 mm stub; old loop gone | | OK |
| MID to GND | 1.25 zone; 0.95 track to Q802.2, **0.74** pad Q802.6 to the GND track at Q802 (301.93,118.29); 0.44 land pattern | 1.25 | accept: at the land pattern; a bridge removes the BQ half only |
| MID to +BATT | 13.5 | 1.25 | OK |
| MID pour at Q801 | 3.0 x 2.4 zone over all source pads; 0.8 neck gone | | OK; 0.20 to Q801.4 gate (clamped, DRU). A bridge there = gate on source, off |
| REG2 to +5V / +3V3 / GV14_EN / IO0 / EN | 1.095 / 0.782 / 9.2 / 0.651 / 0.563 | 0.5 | OK |
| REG2 nearest others | RST_SHUT via 0.202, CS 0.202, SCLK via 0.204, BOARD_NTC 0.205 | | accept: fails off, or 3.3 V through 1 k / 33 k; DDSG still rules. Longest neighbour is FLEX_NTC4 (about 20 mm at 0.24 B.Cu, est. length): 33 k / 10 k, harmless |
| GV14_EN to IO0 | 1.10 | 1.0 | OK |
| GV14_EN neighbours | pads 33 and 35 NC 0.37, U801 pin 1 NC 0.35, GND 0.20; next non-GND: 0.55 (its own buffer output) | | OK, no driven net near |
| DDSG to REG2 | 0.326 (via to U401.34) | | (b) |
| DDSG to GV14_EN / +5V | 5.0 / 1.96 | | OK |
| SW | **F.Cu only, 8.3 mm2, no vias**; 0.8 track to 1.2-2 wide pour; 0.216 to BOOT, 0.265 to GND | short, wide | OK |
| GND vias at U301.2 | 1.86, 2.90, 3.70 mm | 3-4 more | (f) |
| R1311 | 1.8 M [board]. | 1.8 M | OK; bench-checks 10a still says the board file has 2.2 M: delete |
| H202 / H204 / H203 keep-out | 3.48 to copper on all layers (r 3.5 polygon) | 3.5 | OK |
| H201 | 4.50 copper-free on all layers | 4.5 | OK |
| CHG_RLY_X / CHG_MID | 1.25 to GND, 1.25 +BATT / MID 0.60 GND | | unchanged OK |

## 4. Declared shortfalls (item 3)
| Item | Judgement | Reason and risk if it bridges |
|---|---|---|
| (a) REG1 to +BATT 0.316 at J206.1 | **Fix now (F3)**: one endpoint | Not at (133.9,114.7): that is the via; the closest point is (136.3,112.4). Bridge: 14.6 V on REG1 (abs max 6 V [ds]), BQ dead and DDSG undefined, EN gets 14.6 through 10 k. Both BQ-side buffers are then undefined, so it attacks the interlock's independent half. J206.1 is a hand-solderable PTH pad. Not an uncommanded close by itself. Masked track; low likelihood. The fix is free |
| (b) DDSG to REG2 0.327 at U401 | **Accept** | REG2 pad is inside the BQ land pattern (pads 0.72 apart, RST_SHUT pad between). Measured 0.326: DDSG via to pad 34. Bridge: DDSG stuck high, Q802 on until the ESP32 opens: one half lost, the other works. Next rev: move the via 0.2 mm |
| (c) C415 3.3 mm | **Accept** | Pad to pad 3.28 [board], GND via 0.92 from C415.2. 2.2 uF, loads are 2 buffers with their own 100 nF (C802, C1002). TI minimum 1 uF [doc]. No gate risk |
| (d) C1203 without a via | **Accept** | It is the eFuse dV/dt timing cap, 47 n, microamps; nearest GND via 2.5 mm. Noise on soft-start only. C1204 and D1201 now have (204.1,146.2) at 1.7 |
| (f) one more GND via only | **Accept; next rev add one** | Three vias within 3.7 mm of U301.2, input caps close the hot loop on F.Cu (C301 return via 0.92). Heat: about 1 W class est., not checked; check case temperature on the bench |
| (i) RST_SHUT 7 vias / 142 mm | **Accept** | 57.4 + 84.1 = 141.5 mm, 7 vias [board]. SCLK neighbour gone (0.26 only at R511, trk-trk 0.91). Level input, 100 k at BQ, driven through 1 k. All its 0.2 mm neighbours (CS, +3V3, +5V via 0.221 at (142.3,137.9), REG2, DDSG pin) bridge to "high" or "low": high = BQ reset/shutdown, coil off; low = recovery action lost only. Coupled runs within 0.35 mm are only a few mm each (est.): negligible |
| (j) J202.5 solid pad | **Accept J202.5, but the statement is wrong: see F2** | All GND pads are solid on F and B. J202.5 is also solid in In1 and In2: four layers, hand rework needs a preheater. Assembly house only; not electrical |
| (e) (g) (h) | not in my brief | not checked |

## 5. What the fix batch changed or broke (item 4)
- DRC refilled, all severities, parity: **0 violations, 0 unconnected, 0 parity**; no exclusions; 5 ignored rule types (footprint filter/type mismatch, missing courtyard, track-not-centred-on-via, tuning), none relevant. Saved fills = refilled fills. ERC: 0 errors, 1 warning (U401.38 pin type), same as pass 4. Board netlist = schematic netlist. [board]
- Net changes old to new are exactly the listed ones: six series R, R307, PRE_PUMP/LED_DATA to 36/37. Moves: C414/C415 swap, R1309, R1311 value, R807. 197 footprints. **No unlisted change.** [board]
- **In2 split:** now also crossed by BQ_REG1 and R1309-R1310 mid node, both DC; BQ_SCLK/MOSI/MISO/CS/RST_SHUT/ALERT, LED_DATA, GV14_EN, PRE_PUMP and SW don't cross. Compared the same way (> 0.2 mm over each net), the old list plus these two is the new list; pass 4's CC1 and USB_ESD_D_P marginal overlaps fall below my threshold on both boards. In1 GND is one fill. [board]
- **R1309-R1310 node (4.4 M IMD bias): 64 mm of track, F and B**, 0.21 from FLEX_NTC4 via and IMD_ADC, 0.29 from +BATT at R1309.1. +BATT leakage or a bridge makes the bias 2.2 M: wrong r0, nothing energised; the one-point calibration would hide it if present at calibration. Accept; add to the 10a note "r0 within 0.02 of 0.3125 before storing" (already the pass rule). m3 itself is done: the 37 mm B+ tour is gone.
- **New single faults that close the coil: none from the batch.** I re-walked X2, MID, GV14_EN, D801-K, Q802-G, DDSG, REG2 and REG1 neighbours. GV14_EN lost its IO0, LED_DATA and PRE_PUMP neighbours (three entries of pass 4's table are gone). Left uncommanded: Q801 D-S or D-G, U801 stuck, GPIO41 stuck, +5 V overvoltage, X2-GND, and X2-LOAD+ (F1, not new). The bench-checks wording for L2 is right.
- L1 OK except F1. L2 OK. L3 OK for six lines (N1). L4 OK. L5 OK. L6 is main-battery's.
- 3 U401 GND pads (20, 38, 41) and J201.6 reach GND only by a 0.2 track [board]; same class as before, fine.
- Two 0.5/0.2 vias (MOSI one of them): 0.2 mm drill is a price step at some fabs; check the quote (not checked).

## 6. Not checked
Freerouting, fab files, render and silk; BQ TRM and REG1/REG2 behaviour on real silicon; LMR60430 open-VOUT behaviour; NTS-400P input capacitance; coil figures (doc only); PCBWay/NextPCB rules; thermal rise; E1 with real parts (bench I3); flex, harness, deck 2.
