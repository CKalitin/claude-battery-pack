# Design review, pass 8: BMS on-board fuses and moved GV14 block (2026-12-01)

Basis: `lanes/pcb/bms/hw/bms.kicad_pcb` md5 **9894ab56c7ee3f4176ae3330bb6e1f81** (checked at start and again mid-review), compared with 38a41502 (853ad33~1). Own kicad-cli 10.0.8 exports (DRC refilled, ERC, parity, netlist) and own shapely measurement on refilled copper. Trial edits only in /tmp. KiCad mm.
Labels: **[v]** verified by me on board/netlist, **[ds]** read in the maker's sheet, **[doc]** repo says so, **[calc]**, est., **not checked**.

## 1. Verdict: OK FOR FAB QUOTE. NOT OK TO ORDER until G1-G4 are done
No edit below changes outline, stack-up or bought parts. The fuses are electrically in series. The problem is what surrounds them: copper and brass that can bypass them or the contactor. DRC can't see it, because the two new nets (`Net-(J203-Pin_2)` = BATT_IN, `Net-(J203-Pin_4)` = LOAD_IN) are in no net class or DRU rule and KiCad doesn't treat a clip body as copper.

| # | Sev. | Finding [v] | Edit (tried together in scratch) |
|---|---|---|---|
| **G1** | **MAJOR, new** | **BATT_IN pour is 0.40 mm from J203.4 (LOAD_IN), on F and In2**, at (307.8, 145.56) / (308.2, 145.56). A bridge joins pack + to LOAD+ **with no fuse and no contactor**: both interlock halves, precharge and F201/F202 all bypassed, only the 250 A main fuse and 18 AWG left. Before: J203.2 to J203.4 was 3.46 mm pad to pad; the near gap was In2 +BATT to J203.4 at 0.30, behind both inline fuses | Pour right edge x <= 307.0 (y 142.6-152.2), left edge x >= 303.2; no unused In1/In2 rings on J203.1/3/5 (remove "except start and end": outer pads stay); DRU: {BATT_IN, +BATT} to {LOAD_IN, LOAD_P} >= 1.0. Result: BATT_IN-LOAD_IN 1.205 In2, 1.28 B |
| **G2** | **MAJOR, new** | **Clip bodies lie flat on masked GND pour.** The 3517 has a flat 6.3 x 6.4 brass base [ds K75p52]; KiCad's fab outline puts it over F.Cu GND: **F202.1 (LOAD_IN, unfused) 31 mm2**, F201.1 (BATT_IN, unfused) 9.9, F201.2 (+BATT) 32, F202.2 (LOAD_P) 33. Solder mask is not insulation: one scratch or burr = pack + to GND **upstream of the fuse** (440-970 A, main-battery est.) | F.Cu no-fill areas: (287.4-294.85, 123.7-131.3) for F201.2, the same +/-3.8 mm round F202.2 and F202.1 (303.75-311.2); BATT_IN F pour enlarged under F201.1 to (303.2, 123.8)-(312.4, 131.2). DRU BATT_IN, LOAD_IN, AC_SENSE to any pour >= 0.6 (now 0.30 at F201.1, F202.1, J206.5) |
| **G3** | **MAJOR, new** | **BATT_IN clip to LOAD_IN clip: 1.15 mm of air** (pitch 7.5, base 6.35; the spring flares and fuse swaps can make it less). Bare brass on both sides, same unfused contactor bypass as G1. A dropped washer or a tool does it. Same 1.15 between the +BATT and LOAD_P clips | Move F202 4 mm up: centre y 120.0 -> **116.0** (pack y 25.0 -> 29.0; gap 5.15 mm). Nothing but one GND via is there [v]. And/or the 3517C covers [ds: catalogue option; live-part exposure after fitting not checked]. main-battery fixed the centres: agree first, fuse_202 in tower17.py follows |
| **G4** | **MAJOR, new** | **X2 is 0.526 mm from R909.1 (PRE_PUMP, ESP32 GPIO44) at (283.89, 131.6), 0.525 from R909.2, 0.825 from D901.3.** R909/D901 pads are soldered. Pass 6 wanted >= 1.0 and the old board had no non-GV14 net under 1.1. X2 sits at 14.6 V behind a 3 ohm coil: a bridge to PRE_PUMP pulls the coil through the ESP32 clamp, i.e. up to amps into GPIO44 and the 3V3 rail; a pin that fails short to GND is X2-to-GND (coil on, nothing opens it) [calc/est.]. pcb's list of X2 gaps leaves it out | Corners (283.9,130.9)->(283.6,130.6), (286.5,130.9)->(286.6,130.6), (288,132.4)->(288.6,132.6), (288,140.56)->(288.6,141.16); the 1.4 mm legs 1.0 mm wide. DRU: X2 tracks to other nets' tracks/pads >= 1.0 (not to own-part nets; keep the 1.25 pour rule last or scope this to non-zones, else it silently overrides it). Result: 1.025 to R909.1, 1.425 to D901.3, GND 1.25, +BATT 1.455, LOAD_P 1.107 |
| G5 | MINOR | **The bypass gap is 0.30, not the 0.4 that pcb states.** In2 +BATT plane to BATT_IN at J203.2 (305.55, 152.39): **0.301**; pour to plane 0.40. In2 +BATT to LOAD_IN at F202.1 (310.18, 118.65): **0.300**, to LOAD_P at F202.2 (295.59, 119.20): 0.301 and via (298.0,134.9) 0.30. +BATT-LOAD_x bridges energise the load past the GV14 behind F201 only (F202.1) or both (F202.2), and the same gap was there before at J203.4 | Same DRU rules: BATT_IN-+BATT >= 1.0, +BATT-LOAD_x >= 1.0. One left: B.Cu LOAD_P track (296.8, 134.9-141.6) to +BATT via (298.6,139.1) 0.90: move the via 0.1 |
| G6 | MINOR | 5 A fuse, wrong copper: see section 2 "I2t" | widen if free |

**Trial of G1-G5 in scratch [v]:** refilled DRC, 0 unconnected, one clearance item (the 0.90 in G5, real and left for pcb), 2 cosmetic warnings (silk "2A T" over a pad since F202 moved; J203 differs from library). GND still 1 fill on In1 and In2. I did not check the CAD, the assembly sweep or fab output for it.

## 2. Fuses (item 1)
| Check | Result |
|---|---|
| DRC / unconnected / parity / ERC | 0 / 0 / 0 / 0 errors + the 1 known warning; no new rule types ignored (5 ignored, as pass 6) [v] |
| In series | BATT_IN = {J203.2, F201.1} only; LOAD_IN = {J203.4, F202.1} only. +BATT = F201.2 + 15 others **incl. J204.1 (coil X1), J206.1, Q901, U301, D301**; LOAD_P = F202.2, D902, R408, R911, TP901 [v netlist]. No other node, test point or via on the two unfused nets [v] |
| Path round a fuse | None by copper. One electrical path: F201 can be back-fed, section 3 |
| Copper path to F201.2 | +BATT joins the In2 plane only (no F/B track); thermal gap 0.3, 7.7 mm of spoke contact per pad, 2 pads [v]. Ample for 5.2 A |
| Unfused copper | BATT_IN: pour F + In2, about 24 mm J203.2 to F201.1 (pad centres 151.5 -> 127.5), 2.55 wide over y 130-142, **narrowed to 2 x 0.69 mm per layer (4 x 0.69) past J203.5 at y 144-147**. LOAD_IN: B.Cu 1.5 mm, **30.0 mm** + 6.8 between the clip pads [v/calc]. Wire runs 104 and 67 mm [doc harnesses], so tap to fuse about 130 and 100 mm: inside 178 mm [calc]. The 0.7 necks shrink to about 1.6 mm total after G1: 264 A2s [calc], still 2.7x F201's melting I2t |
| Interrupt rating | **[ds] I read the cartridge sheet SPT 5x20 (0001.2511, 0001.2507), not only the pigtail one: both "1500 A @ 150 VDC" (5 A, note 2) and "1500 A @ 300 VDC" (2 A, note 1), UL.** Dated **16.06.2014**: confirm on the current sheet before ordering. Time constant not stated. Versus 440-970 A (main-battery est., not checked by me): 1.5-3.4x |
| BOM | F201 0001.2511, F202 0001.2507 = the cartridge order numbers [ds]; clips 3517 x 4, 15 A UL [ds]. Swapped fuses fit each other's clips: a 5 A in F202 is silent; silk "5A T"/"2A T" is there |
| Pulse duty | Coil pick-up 5.2 A x 75 ms = 2.0 A2s against 97.5 typ; precharge 1.46 A decaying against 9.2 typ [ds/calc]. No nuisance opening |
| I2t vs copper | Melting I2t 97.5 (5 A) and 9.2 (2 A), **typical, melting only; clearing not stated** [ds]. 35 um copper, 25 C start, Onderdonk-type est.: 0.2 mm 4 A2s, 0.4 mm 16, 0.6 mm 37, 0.8 mm 66, 1.0 mm 103, 1.5 mm 232. **pcb's statement is right and slightly understated: +BATT spurs of 0.2 and 0.4 mm (22 mm in total) AND the 0.5 and 0.8 mm ones burn before F201.** LOAD_P's thinnest, 0.6 mm, survives F202. Board-level burn, not a fire path to the cells: accept; widen (238.88,146.57) 0.2 if free |
| Clip tails | 3.6 mm leg [ds] - 1.6 board = 2.0 mm below, less than the 2.76 connector tails; inverter 8.2 mm below those [doc] -> about 9 mm. OK (trim flush as usual) |
| Clip height | 8.7 mm [ds] + board top z 322.9 = 331.6, lid inside 337.7 [doc]: 6.1 mm OK [calc] |

## 3. Interlock walk (item 2)
Measured (bms / old board, mm) [v]:
| Pair | Now | Was | Judgement |
|---|---|---|---|
| X2 to GND | 1.25 pours, **1.275 C904.2** | 1.25 | OK (pcb's 1.277 agrees); 1.25/1.875 with G4 |
| X2 to LOAD_P | 1.107 (B, J204.2) | 1.102 | OK, want >= 1.0 |
| X2 to BATT_IN / LOAD_IN | 8.7 / 11.2 | - | OK; not covered by the X2-LOAD_P rule |
| X2 to +BATT | 1.25 In2, 1.571 F201.2 pad (clip base 0.52 planar from X2 at (288,131.4)) | 1.25 | OK: X2-B+ holds the coil OFF |
| X2 to R909 / D901 | **0.525 / 0.825** | > 1.1 | **G4** |
| MID to GND / +BATT | 0.44 land pattern / 5.48 | 0.44 / 13.5 | OK |
| REG2 to +5V / +3V3 / GV14_EN / IO0 | 1.095 / 0.783 / 9.19 / 0.652 | same | OK |
| GV14_EN to IO0 / +3V3 / +5V | 1.101 / 7.9 / 1.11 | same | OK |
| DDSG to REG2 / GV14_EN / +5V / +3V3 | 0.326 / 5.03 / 1.96 / 1.32 | same | OK (pass 6 b) |
| REG1 to +BATT | 0.586 | 0.586 | OK (F3 in) |
| CHG_RLY_X to GND / +BATT / AC_SENSE / R1006-2 | 1.25 / 1.25 / 3.35 / 1.35 | 1.25/1.25/3.46/- | OK |
| CHG_MID to GND | 0.60 | 0.60 | OK |
| AC_SENSE to REG2 | **0.643** via (142.86,122.83) | 0.745 | see below |

pcb's "unchanged" pairs are unchanged; all other listed values reproduce.

**New single faults, coil and load**
| Fault | Effect | Verdict |
|---|---|---|
| BATT_IN to LOAD_IN (pour, clips) | load live, no fuse, no contactor | **G1, G3: fix** |
| +BATT to LOAD_x (In2) | load live behind F201 (5 A) or both; a light load stays live, BQ/ESP32 cannot open it; also reads as welded | **G5** |
| X2 to PRE_PUMP | G4 | **fix** |
| BATT_IN to +BATT | F201 bypassed, silent | G5; bench: pull F201, board must be dead |
| **F201 opens in flight** | **The coil does NOT drop.** LOAD+ (contactor closed) back-feeds +BATT: F202 -> R911 10 ohm -> body diodes of Q902, Q901 (same orientation, source to B+) [v netlist]. GV14 holds at 0.23 A, drop-out <= 0.5 V [doc]. At about 2.5 W total: +BATT about 10.7 V, 0.23 A, R911 0.5 W, F202 fine, runs on indefinitely [calc]. Heavy load (LEDs, > about 4 W available) collapses it, ESP32 resets, contactor opens under load. **A board short that blew F201** puts up to 1.3 A / 16 W in the 5 W R911 (F202 2 A doesn't open) until the coil drops out, or longer if LOAD+ is held up [calc]. Not an uncommanded close, and it can't re-close. Coil current at the instant freewheels via D301 | **Firmware/bench:** Nothing confirmed measures +BATT directly (PACK = LOAD_P; IMD feed R1309 is on +BATT, so r0 shifts). Bench: pull F201 with contactor closed; record what opens and R911 temperature. Interface.md's "back-feed only with a welded relay" is incomplete. Topology was the same with inline fuses: **pre-existing, not recorded** |
| **F202 opens (or clip loose)** | LOAD_P (PACK, D902, R911) floats off the bus. **Precharge then "completes" instantly into nothing and firmware may close the GV14 onto uncharged inverter capacitors**: precharge defeated silently by one open fuse. Weld check blind. Same with a loose wire before | **MUST test:** P3 hold (both off, 300 ms, LOAD+ >= B+ - 1 V) may catch it, but the open node has only nF and up to 1 uA FET leakage feeds it, so it may hold up. Bench: pull F202, boot must refuse to close. If not: require LOAD+ to fall after precharge with a known load, or a P-step that shows the capacitance. BQ's 189 ms PACK rate can't see the 47 ms rise [doc] |
| LOAD+ precharge misdrive | Two series FETs, ch. 2 AC-coupled: unchanged. Only new neighbour is G4 | OK after G4 |
| AC_SENSE to REG2 (0.643 / 0.836 pad) | 14.6 V on U802/U1002 VCC and BQ REG2: **lower (BQ) halves of both drivers undefined**; ESP32 halves still act. BQ damage can spread through the six 1 k lines and BUTTON-D404-TS2 (N1) as in L3: **not bounded**, not a direct close | Accept with a bench row; free 0.2 mm: move AC_SENSE corner (143.9,121.5)-(143.9,122.6) to x 144.1 (not tried) |
| AC_SENSE to J206.6 (0.6) | J206.6 has no wire: harmless | OK |
| AC_SENSE to DDSG, B.Cu under J206.5: **0.297** (track y 117.7), and FLEX_NTC4 0.230 | DDSG at 14.6 V: BQ half stuck, BQ likely dead; ESP32 half still opens. Can't be spread (CHG_RLY_X has 0.06 spare). Pre-existing, pcb lists only REG2/J206-6 | Accept, add to the fault table |
| AC_SENSE to GND (0.30 pours; unfused) | **"Behind the 30 A MRBF" is true only from the pack. From the charger, pin 30 has no fuse:** charger current limit into 22 AWG. With the pack side on, 22 AWG is about 8,900 A2s [calc]; MRBF 30 A clearing I2t not checked | G2 rule (>= 0.6); say both directions in H5. R at the source remains the real fix, Chris ruled out wire parts |
| R1006-2 track 0.207 to J207.2 (INV_CN301_B), 100 k on one side | harmless | OK |

J206 and J203 are both 0039300060 2x3: cross-plugging puts odd pins against even NC pins, so it stays harmless **only while J203.1/3/5 and J206.2/4/6 are NC**. Do not use J203.5 to widen the pour.

## 4. GND and stitching (item 3) [v]
- GND vias 348 -> 344: 23 removed, 19 added; 16 of these are the block's own vias moved 21 mm, so net **7 removed, 3 added** matches pcb. (144.13,118.65) became (144.13,119.85).
- **No islands:** GND is one connected component on both boards; In1 one fill (12,815 -> 12,739 mm2, clip and fuse holes), In2 one fill. F 53 fills (was 52: the new one is 0.3 mm2 round via (306.95,147.45) between J203.1/.4/BATT_IN: delete it with G1). 13 F and 6 B fills hang on one via; same class as before.
- Coil loop: J203.2 -> F201 -> In2 -> J204.1 -> coil -> X2 -> Q801/Q802 -> **4 vias at (280.93/282.12,116.25), (281.52/282.72,115.45)** -> In1 -> J203.6. Vias moved rigidly (0.30 and 1.1 mm from Q802 sources). Q802 to J203.6 is now about 34 mm, was about 27; In1 is unbroken on that line. 5.2 A x 75 ms across 4 vias: fine [calc]. **The nearest other GND via is 4.4 mm away** and the (306.95,124.95) via that helped before is gone: add 2 vias near (279.5,116) and (283.5,116.5) if free.
- In2 split crossings: 15 -> 16; the one new one is LOAD_IN (DC, crosses the BATT_IN/+BATT gap). No GV14_EN, DDSG, SPI, SW or PRE_PUMP crossing changed.

## 5. Required before ordering
1. **G1, G2, G3, G4** edited, refilled DRC with the new DRU rules; put BATT_IN and LOAD_IN into a net class or name them in the CHASSIS and X2 rules.
2. G5 rule; F202 centre agreed with main-battery (or covers), tower17.py updated.
3. F202-out and F201-out bench rows; G-series faults (BATT_IN-LOAD_IN, F201 back-feed, F202 false precharge, X2-PRE_PUMP, AC_SENSE rows) in bench-checks.md, decisions B34a corrected (0.30, not 0.4).
4. Current Schurter SPT sheet (mine and pcb's are 2014) with the 1500 A DC line and clearing I2t.
5. Independent look at the edited board (only the G edits).
A fresh quote can go out now on the present files; the edits don't move price drivers (est.).

## 6. Not checked
Freerouting, fab outputs, silk, CAD, assembly sweep; main-battery's 440-970 A and MRBF curves; Keystone clip retention, end-stop and vibration; DigiKey stock/price; NTS-400P input capacitance; BQ PACK load and pin behaviour with BAT = 0 and live taps; GV14 drop-out on the real part; thermal rise of the 0.7 necks; current SPT sheet.

## 7. Addendum: pcb's corrections checked, and AC_SENSE to DDSG (same board, md5 re-checked)
**pcb's numbers, re-measured [v]:** J206.5 to FLEX_NTC4 0.230, BQ_DDSG 0.297 (B.Cu); REG2 0.643 (F.Cu); BATT_IN to GND (no pours) 0.828, to LOAD_IN track 1.280; LOAD_IN to GND 0.451, to J203.5 0.518; 36.8 mm of LOAD_IN. All agree. **Tracks and pads only, so they hide the worst ones:** with pours, BATT_IN to LOAD_IN is **0.40** (G1), to +BATT **0.301** (pad J203.2 to plane; 0.40 is pour to plane), to GND 0.30; LOAD_IN to +BATT 0.300. The "F201/F202 open" effects are from netlist + calc on my side too: not simulated, not measured.

**G7, MAJOR (upgraded from "accept" in section 3): AC_SENSE to BQ_DDSG, 0.297 mm, B.Cu, J206.5 soldered pad against track y 117.7.** Present in 38a41502 too (0.297) [v]; the new part is that the 1 A fuse in that wire is gone. (My "can't be spread" was about moving the track; shrinking the pad works.)
- Stress: DDSG abs max VSS + 6 V [ds SLUSE13B 7.1]; U802 input 7.0 V [ds SN74LV1T34]. 14.6 V exceeds both, no resistor in the bridge path; source is the pack behind 30 A when the relay is closed, or the charger with no fuse. A 14.6 V feed also goes through the 0.2 mm track (4 A2s est.), which may burn: outcome random.
- **Not an uncommanded close by itself:** Q801 (ESP32 half) is in series [v]. Both gate orders still need GV14_EN.
- **What it defeats:** Q802 can be stuck on and the BQ damaged by the same bridge, so the independent cut-off AND the cell monitor go together (one common cause). Opening then rests on the ESP32 noticing SPI loss (selftest-spec: CRC > 1 % over 10 s). Damage may spread: REG2 (U802 supply) feeds U1002, so the charger relay's BQ half too; BQ to ESP32 through six 1 k lines (about 8 mA each) and BUTTON-D404-TS2 unlimited (N1). **Second-half loss not bounded.** Exposure: whenever AC_SENSE is live, i.e. charger on or relay closed; so the bridge may first bite after the boot self-test passed.
- Detection: with AC on at boot, "DDSG as GPO low" reads wrong or the BQ is silent: no close. Bridge first made while running: SPI loss only. Add: BQ SPI timeout must open both relays at once (well under 10 s), bench row with 14.6 V through 1 k on a sacrificial board.
- **Edit, tried in scratch with G1-G5: make J206.5 a 2.7 mm round pad** (now 2.7 x 3.7 oval; drill 1.8, ring 0.45; signal pin, uA). Result [v]: **DDSG 0.797**, FLEX_NTC4 0.647, CS no longer under 0.85 in the list, GND pour 0.6 (G2 rule), REG2 via 0.643 unchanged. No track moves, CHG_RLY_X keeps 1.25. DRC result: no new clearance or unconnected item, one more library-mismatch warning (J206). Same for J206.4/.6 is optional. Check the fab's/assembler's ring minimum for 1.8 mm pins (not checked). DRU: AC_SENSE to {BQ_DDSG, BQ_REG2} >= 0.6.
- Other AC_SENSE neighbours: REG2 0.643 same class of damage, at >= 0.6 accept; FLEX_NTC4 (33 k/10 k) harmless; J206.6 NC harmless.

**Verdict unchanged in kind:** OK for fab quote; before order G1-G4 **and G7**, G5 recommended. Section 5 item 1 becomes G1-G4, G7.
