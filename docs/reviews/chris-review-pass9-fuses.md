# Design review, pass 9: BMS fuse board after the pass 8 edits (2026-12-01)

Basis: `lanes/pcb/bms/hw/bms.kicad_pcb` md5 **de192068103f4aedf87f8e8a1ddc8c28** (checked at start and end), against 9894ab56 (853ad33). Fresh reviewer; nothing written in the repo. Work in /tmp/pass9. kicad-cli 10.0.8 refilled copies (refill leaves the md5 of both boards unchanged, so the stored fills are current), own shapely code over pads, plated barrels, vias, tracks and fills on 4 layers. Coordinates are KiCad mm.
Labels: **[v]** measured/read by me, [ds] maker's sheet, [calc], est., not checked.

## 1. Verdict: OK TO QUOTE. OK TO ORDER AFTER THE NAMED EDITS (section 2)
G1, G2, G3, G4, G5 closed. G7 closed. No BLOCKER and no MAJOR on the board. Three board points (one is an undeclared regression), fab-note points and document gaps remain. None moves a part or the outline. **The inner copper weight must be fixed before any order.**

## 2. Edits before ordering
| # | Sev. | Finding | Edit |
|---|---|---|---|
| **N1** | **MINOR, regression, undeclared** | `pass8_g.py` deletes every LOAD_P B.Cu track with y < 135 and x > 287. It re-draws only the F202 part: **the 1.0 mm B.Cu link (296.8,134.9)-(298.0,134.9) is gone [v]**. B.Cu now joins by accident where a 1.5 mm track and a 1.0 mm one overlap: **neck 0.4-0.5 mm wide** (was 1.0) [v, erosion]. The F.Cu path through the two vias and 1.0 mm tracks at D902 is intact, so there is no open circuit, and 1.46 A is fine [calc]. DRC can't see it. | Put the 1.0 mm link back. Tried in scratch [v]: neck 1.0 again, DRC clean |
| **N2** | **MINOR, should do** | **Unfused BATT_IN neck beside J203.5 is now 0.40 mm on F + 0.85 + 0.34 mm on In2** (y 144-146; was 2 x 0.69 per layer) [v]. With 1 oz inner: about 260 A2s. **With 0.5 oz inner (accepted in fab-notes, used in the NextPCB quote): about 100 A2s, the same as F201's typical melting I2t 97.5, and clearing is higher.** A downstream short can then open the board copper, upstream of the fuse, together with F201 (pass 8's 264 A2s assumed 1 oz) [calc, Onderdonk-type, +/-50 %] | **State 1 oz inner in fab-notes and strike "0.5 oz is acceptable"** (PCBWay standard inner starts at 1 oz [v page]). Optional: left edge 302.9 for y 142.6-152.2. Tried [v]: F neck only 0.40 -> 0.53, because J203.3's pad then limits it; all other gaps unchanged. NextPCB needs 1 oz explicitly |
| **N3** | **MINOR** | BATT_IN pour to GND vias 0.402: see section 5 | rule BATT_IN to GND (all items) >= 0.6. Tried [v]: 0 violations, BATT_IN-GND 0.600, pour still >= 1.65 mm wide. Leave LOAD_IN and AC_SENSE out of that rule or move their vias (0.451, 0.492) |
| **N4** | **MINOR, documents** | bench row 17's pass criterion can't be met for two of its pairs, and rows 15-16 omit effects (section 6) | reword |
| **N5** | **MINOR, documents** | `fab-notes.md` still opens with md5 38a41502 and 177 placements / 66 lines. `interface.md` line 63 and signal-wiring.md still say 5 A / 2 A ATM inline holders. fab-notes "Do not fit steel screws at H202" names +BATT and GND: **BATT_IN (unfused, F.Cu) is now 3.75 mm and LOAD_IN (B.Cu) 4.05 mm from H202's centre [v]**; a 7 mm steel washer would be 0.25 mm from unfused copper | update; keep nylon |

Pass 8 items that still stand: current Schurter sheet with the 1500 A DC line and clearing I2t (only the 2014 sheet is on record); CAD run with F202 at y 29 (model has it at 29.0, F201 at 17.5 [v]; result not checked).

## 3. Positive control and G1-G7
**Control [v]:** my code on 9894ab56 gives BATT_IN-LOAD_IN 0.400, BATT_IN-+BATT 0.301, LOAD_IN-+BATT 0.300, +BATT-LOAD_P 0.301, X2-PRE_PUMP 0.526, X2-C903 node 0.525, X2-D901.3 0.825, DDSG 0.297, REG2 0.643, NTC4 0.230, GND under the clips 3.99 / 32.8 / 32.1 / 33.6 mm2. These are pass 8's bad values.

| Item | Old -> new (zones included) [v] | Judgement |
|---|---|---|
| **G1** BATT_IN-LOAD_IN | 0.400 -> **1.205** (In2 pour to J203.4) | **Closed.** Rings off J203.1/3/5 on inner layers confirmed. The NC pin J203.5 sits in between: BATT_IN pour 0.40 to it, LOAD_IN track 0.518. That takes **two** bridges, but the first is silent (NOTE) |
| **G2** copper under clips | 0 mm2 of foreign F.Cu copper in all four 6.4 x 6.4 bases; nearest GND pour 0.53 (F201.2, F202.2), 0.52 (F202.1), 1.11 (F201.1; its base is on its own BATT_IN pour). BATT_IN, LOAD_IN, AC_SENSE to GND pours >= 0.600 | **Closed.** Tracks and vias are still allowed in the no-fill areas; none is there |
| **G3** clip to clip | F202 at y 116; clip base gap 1.15 -> **5.06-5.15** | **Closed.** Covers 3517C still optional, not needed for this gap |
| **G4** X2 | PRE_PUMP **1.025**, C903 node **1.025**, D901.3 **1.425**; GND 1.25, +BATT 1.25 (as before), LOAD_P 1.107 (as before) | **Closed.** No other net below 1.0 except the driver's own land patterns (D801-K, MID 0.44; R807 0.8) |
| **G5** | BATT_IN-+BATT **1.000**; LOAD_IN-+BATT **1.000**; +BATT-LOAD_P **1.001** (R911.2; was 0.301) | **Closed.** Pads of one part (Q901, Q902, D902) excluded by nature |
| **G7** AC_SENSE | DDSG **0.797** (pcb 0.795), REG2 **0.839**, NTC4 0.647, GND 0.492 (via (144.13,119.85)) | **Closed** |
pcb's own list agrees within 0.005 mm. The other interlock pairs (MID, REG2, GV14_EN, IO0, DDSG-REG2, REG1, CHG_RLY_X, CHG_MID) are unchanged to 0.001 [v].

**DRU rules fire [v], one injected track each, refilled:** BATT_IN-LOAD_IN, BATT_IN/+BATT, +BATT-LOAD_P, +BATT-LOAD_IN, AC_SENSE-DDSG, AC_SENSE-REG2, X2-PRE_PUMP, X2-C903, X2-LOAD_P, CHASSIS-unfused: all report the intended rule. Removing the pass 8 block and refilling brings back 0.300 (BATT_IN, LOAD_IN to +BATT and GND; AC_SENSE to GND), so the fills depend on it. **BATT_IN-LOAD_IN 1.205 doesn't come from the rule but from the drawn outline**; the 1.0 rule guards it. No later rule loosens an earlier one: X2's 1.0 rules name nets that have no pour, so the 1.25 pour rule stands. D901-K was not injected.

## 4. Regressions
- **Full diff [v]:** schematic files, .kicad_pro and library identical; footprints 199/199, only F202 moved (4.0 mm); pads 670/670, **no net changed**; pad shape: J206.5 only, plus inner rings on J203.1/3/5. Tracks and vias: the G edits (X2, LOAD_IN, LOAD_P, AC_SENSE), +BATT via (298.6,139.1) -> (298.72,139.1), GND via (306.95,147.45) out, (279.5,116.0) and (283.5,116.5) in. Zones: BATT_IN F and In2 outlines, 3 no-fill areas. DRU: 6 rules added, none edited. **Only unexplained change: N1.**
- **DRC refilled, all severities: 0 errors, 2 warnings** (J203, J206 differ from the library; expected), unconnected 0, parity 0. ERC 0 errors, the 1 known pin_to_pin warning. 5 ignored checks, as before.
- **GND [v]:** one connected component; In1 one fill (12,739 mm2), In2 one fill (7,159 mm2). F 53 -> 52 fills (the 0.28 mm2 speck is gone), B 21 -> 22. No fill without a via; one-via fills F 15 -> 14, B 6 -> 6. The two new vias are outside Q802's pads and courtyard.
- **X2 narrowed to 1.0 mm** (about 10 mm long): 5.2 A x 75 ms = 2 A2s against about 100 A2s [calc]. Fine.
- F201.2's clip brass (+BATT) to the X2 track under mask: **0.37 mm in plan (was 0.45)** [v]. A bridge holds the coil OFF, but the next close then puts F201 across Q801/Q802. F201 should open; the FETs may be lost. NOTE, no edit: more room here eats into G4.

## 5. Placement, pads, BATT_IN to GND
- **F202 at (310.855, 116):** courtyard 112.58-119.42. H204 courtyard 4.13 mm away, nylon head (r 2.8) about 5.0 mm from the clip. FID2 6.3, Q802 3.0, F201 4.65. Board edge 313.45, clip brass to 310.7: 2.8 mm. F201 to H202 courtyard 3.63. No overlap [v].
- **Silk:** "2A T" moved with F202, same position relative to it as "5A T". The two REF texts don't overlap pads, and DRC gives no silk warning. I did not look at a render.
- **Tails:** F202 nets on F/B: nearest foreign copper is GND pour, 0.60 at F202.1, 0.30 at F202.2 and F201.2 (fused nets). Nothing new under the tails [v]. CAD clearance below: not checked.
- **J203 latch:** J203 courtyard starts at y 142.71, H202 (134.55-141.45) lies between it and F201 (ends 130.93). F202 is further away than before. No conflict [v]; hand access not checked.
- **J206.5, 2.7 round, 1.8 drill: ring 0.45.** Published: PCBWay 0.15 standard; 10 mil (0.254) outer, component hole, 1 oz (advanced table, same page); 5 mil on its older advanced page. NextPCB 3.5 mil at 1 oz; "enlarged by 0.2 mm in production" is ambiguous. Even with a 0.1-0.2 mm larger drill the ring is >= 0.35. **OK** (pages read through a fetch tool, not by eye; assembler limits not checked). Sources: [PCBWay](https://www.pcbway.com/capabilities.html), [PCBWay advanced](https://www.pcbway.com/advanced-pcb-capabilities.html), [NextPCB](https://www.nextpcb.com/pcb-capabilities). J206.5 carries uA; two pegs hold the header.
- **BATT_IN pour to GND via: acceptable as it is, not a must-fix.** It is **four** In2 vias at 0.402 ((303.40,134.50), (303.40,138.70), (303.70,133.20), (303.70,137.40)) and three on F, plus a GND track end on F at 0.402 [v]; pcb names one. Not contact with a brass part or an exposed pad; F is masked and the vias are tented; 14.6 V over 0.4 mm of FR-4 is well above any spacing limit and 4x the fab's. The consequence (pack + to GND ahead of F201: 18 AWG, 250 A MRBF only) makes it worth the one-line rule in N3, which costs nothing.

## 6. Fault table, rows 15-18, single faults
- **Row 15 (F201 open): honest on the main point** (coil is not dropped, LOAD+ back-feeds). Missing: (a) a **board short** that opened F201 puts up to 1.3 A / 16 W in R911 and F202 won't open (pass 8 calc); (b) state the precondition: LOAD+ discharged, USB and AC unplugged, or the board isn't dead. The cell taps reach the BQ through R401 (U401 VC16), and BAT is diode-fed from +BATT through D401/D402 [v], so "dead" should mean rails dead, with BQ pins measured separately.
- **Row 16 (F202 open): honest** ("Today P1-P4 may pass"). I read P1-P4 in `selftest.c`: nothing in it distinguishes an open F202; P3 passes if LOAD+ >= B+ - 1 V after the hold [v]. Missing: the **weld check (E_WELD) is blind** with F202 open, and nothing makes the result a release gate. Until row 16 passes, this is a **single open fuse or loose clip that defeats precharge** (GV14 closes onto uncharged inverter capacitors: inrush; not an uncommanded close). Make row 16 a gate for the first close with the inverter connected.
- **Row 17:** "opens the contactor or refuses to close" can't be met for **BATT_IN to +BATT** (F201 intact hides it; only row 15 shows it) and isn't shown for **BATT_IN to LOAD_IN**. 14.6 V through 1 k is 15 mA at most: it tests detection, **not** what a hard bridge destroys, so "record what is destroyed" understates it. The pairs +BATT-LOAD_x and AC_SENSE-GND (unfused from the charger side) aren't in the row. Reword.
- **Row 18:** right, and states plainly that a firmware change is needed before first close. `selftest-spec.md` still says 10 s. `st_monitor` returns E_SPI at once on a failed sample or `spi_bad` [v code]; the caller's timing wasn't traced, not run.
- B35 corrects B34a/B34c (0.30, F201 doesn't drop the coil, MRBF covers only the pack side). **Recorded honestly.**

**Is there still a single fault that...**
| | Answer |
|---|---|
| **closes the coil uncommanded?** | **Yes, the known accepted ones, none new:** Q801 D-S or D-G short, U801 or GPIO41 stuck high, GV14_EN to a high net, +5 V overvoltage (bench-checks list), and X2 to GND, which nothing opens (1.25 mm by rule, 1.25 measured). PRE_PUMP to X2 is now 1.03 mm (GPIO fault closer removed as a likely bridge). Not a new claim of safety: the interlock is still "ESP32 AND no fault" |
| **bypasses both fuses and the contactor?** | **By one copper bridge at a gap under 1.0 mm: none found.** Remaining: BATT_IN-LOAD_IN at 1.205 (In2), clips 5.06+; J203.2-J203.4 adjacent pins in the plug/harness (pre-existing, not a board gap); a tool or loose metal across the two clips. With J203.5 (0.40 + 0.518) it needs two |
| bypasses the contactor with F201 in path? | +BATT-LOAD_x 1.00 everywhere [v]; inside Q901/Q902/R911 the precharge parts (two FETs, 10 ohm), as before |
| defeats precharge? | F202 open (row 16): **yes, open item** |

## 7. Not checked
CAD and assembly sweep, renders, fab outputs, Freerouting, firmware run, harness/plug, Schurter current sheet, 3517 retention, fault current 440-970 A, thermal rise, In2 neck resistance by FE, assembler ring limits, D901-K rule injection, simulation of F201/F202-open effects.
