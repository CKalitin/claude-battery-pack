# Cooling (v16.1 re-run, 2026-11-25)

Model: `cad/cooling_v16.py` (output: [v16-cooling.txt](v16-cooling.txt)). It replaces the v14 area-ratio estimate ([v14-design-notes.md](v14-design-notes.md) §11) with a flow network: fan curve, every perforated plate as an orifice, the 8 mm gap behind the LED board, and three parallel paths at the converter plane (inverter level, charger level, the gaps beside the cells), with a short circuit through the rear holes around the fan.

## Result

| Quantity | v14 estimate | **v16.1 model** |
|---|---|---|
| Heat (UPS case: 400 W out + charging at 25 A) | 75 W | **77.1 W** |
| Front air holes | 287 | **244** (43 lost under control parts, T17) |
| Fan flow / through the box / short circuit | 45 / ≈ 17 / — m³/h | **53 / 11.3 / 41.8 m³/h** |
| Air rise inside the box | ≈ 10 K (allow 10–15) | **12.7 K** ✓ (sealed box: 34 K) |
| Flow along the inverter | not checked | **3.7 m³/h** (0.22 × MEAN WELL's 10 CFM) ✗ |

**The box is fine; the inverter at 400 W continuous is not proven.** The rear-gap growth (18 → 40 mm) and the rear lid cut-outs (filled by the pass-throughs) don't change the picture; losing 43 front holes and the full rear grid's short circuit do.

## The inverter's rating
From the vector data of MEAN WELL's derating curve (NTS-400P-SPEC 2026-03-26, page 3, read with pdf.js):
- **Forced air, "10 CFM fan" 5 cm from the DC end** (mechanical drawing, page 6): 100 % load to 40 °C, falling to 40 % at 70 °C.
- **Natural convection:** about 60 % (240 W) up to about 55 °C, 50 % at 60 °C. ⚠️ The axis labels on this curve aren't evenly spaced; read as labelled.
- The NTS-400P has **no fan of its own**: CN100 is a fan output (12 V, 0.4 A, PWM) for an optional 4020 fan (suggested: CCHV CHT4012BH-W20D).
- Its over-temperature protection shuts it down, so this is a capacity limit, not a safety hazard.

## Options

| Option | Inverter flow (vs 10 CFM = 17 m³/h) | Box rise | Cost | |
|---|---|---|---|---|
| A. As drawn (fan exhausts at the rear, full rear grid) | 3.7 m³/h (0.22×) | 12.7 K | — | ✗ for 400 W continuous |
| A′. Same, **fan flipped to intake** (blows straight at the converter AC ends, 40 mm away) | jet ≈ 5.9 m³/h (0.35×) onto the inverter end ⚠️ (annulus-share estimate) | ≈ 12.7 K | free | better, still short |
| B. **Blanking sheet** behind the rear plate outside the fan circle (5052 .063, black, clamped by the 7 plate screws; holes still visible outside) | 10.1 m³/h (0.6×) | 6.1 K | 1 SCS part, ~$20 ⚠️ | better, still short |
| C. **MEAN WELL's own condition**: 40 × 40 × 20 fan on CN100, 5 cm in front of the DC end | 10 CFM by definition | — | 1 fan ($7.25, Sunon MF40201VX-1000U-G99, Digi-Key, 10.8 CFM) + a bracket | No mount point found yet: the 5 cm spot at x 54–74 sits over the shunt, with nothing under it to fix a bracket to. **Dimensional limits (checked 2026-11-27):** (1) clear height over tray 2 is z 282.3 → lid inside 318.1 = **35.8 mm, less than the 40 mm fan**, so a 40 mm fan cannot stand on tray 2 at either end of the inverter; (2) at the DC end the 5 cm spot (x 54) is the shunt and power bay, and the 20 mm slab right at the DC face (x 4–24) is where the inverter − cable (x 6.7–87.7, z 265–303) and the PP45 leads run; (3) at the AC end (x −222…−182) tray 2 stops at x −183 and the column holds the CN500 plug and the C13. **A 40 mm fan does not fit anywhere it would work.** A 30 × 30 × 10 mm fan (≈ 4–5 CFM ⚠️) would fit in the 35.8 mm height at the AC end, but is half MEAN WELL's condition and the derating curve is only given for 10 CFM |
| D. Limit the inverter in firmware to 240 W continuous (natural-convection rating) | — | — | free | Changes the 400 W spec (owner decision) |

**Decision:** A′ now, because it is free. B, C and D each add a part or change the spec, so they wait for the bench test. Order:
1. **Flip the NF-A14 to intake** (zero parts; the jet then lands on the converters instead of the box pulling air past them).
2. **Bench test** at 400 W pass-through: log inlet/exhaust air and watch for inverter OTP/derating (telemetry list). Target ≤ 15 K box rise, no OTP in 2 h.
3. If it derates: **B** (one flat SCS sheet, no extra fasteners), then **C**.

## Model assumptions (⚠️)
- Fan curve shape between Noctua's two published points (140.2 m³/h free, 2.08 mm H₂O shut-off): p = p₀(1 − (Q/Q₀)^1.4).
- Orifice Cd 0.78 for 4.75 mm plates with Ø4.8 holes and for the 4.6 mm diffuser + board stack with Ø6 holes.
- Converter bodies as a lumped K = 4 on their end-face area; bypass channels K = 1.5. No MEAN WELL data on internal impedance.
- Walls: U = 9.5 W/(m²·K) outside in series with 7 inside (v14 §11); enclosure area 0.563 m².

## Heat sources (UPS case)
| Source | W | |
|---|---|---|
| NTS-400P-112 at 400 W, η 91 % | 39.6 | MEAN WELL spec 2026-03-26 ✓ |
| NPB-450-12 at 25 A × 14.2 V, η 92 % | 30.9 | MEAN WELL spec 2026-07-06 ✓ (v14 had assumed 92 %) |
| GV141BAX coil hold 0.23 A × 12 V | 2.8 | GV14 datasheet rev 28-Apr-2022 ✓ |
| Control board | 2.0 | estimate ⚠️ |
| Shunt module, fan motor, power path at 40 A | 1.9 | estimates / Noctua 0.99 W ✓ |
| **Total** | **77.1** | |

## 80 mm fan (D54, 2026-12-01)
- **Fan:** 80 × 80 × 15 mm, centre y 0, z 270, on the rear plate, blowing in. Candidate SameSky CFM-8015CF-130-301: 34.85 CFM, 0.1 inH2O, 30.1 dBA, 12 V 0.26 A (search summaries of the maker's and distributors' pages ⚠️; not opened). Two wires, no PWM, no tach.
- **Model** (`cad/analysis/cooling_fan.py`, same bounding network as option D, 100 W, rear grid open, LED board and diffuser without holes): ≈ 18 CFM whole-fan, box rise ≈ 8 K mixed. It was 7.3 CFM and 16.5 K with the 40 mm Sunon, under MEAN WELL's 10 CFM.
- **Perforation deleted** (Chris, MB-13): with holes the front path carried 8 % of the fan's air, without holes 1–2 %; mixed rise changes by < 0.1 K.
- **What the model can't say:** how much of the 18 CFM reaches the inverter's DC end (it faces the charger and the inverter, and 61 of the inverter's 100 mm width); recirculation with no front exhaust. ⚠️ Bench test at 400 W.
- **Losing options** (all in MB-13): 50 × 15 (10.8 CFM), 60 × 15 (14.7 CFM, moves the flex connector), 120 × 15 (28.7 CFM, case 14 mm longer), 80 × 25 (does not fit), 80 off-centre.

## Fan fed from the pack instead of the inverter (24 Dec 2026, asked by ops; dropped after firmware's review)

**Result: not done. The fan stays on the inverter's CN100, cable C09 as quoted.** What firmware found by reading its code (not simulated or measured):

- **Fan across the coil: an open coil would look healthy.** The board finds one only at rest, from the coil's low side being low. The fan pulls that line up, so the check is lost, at boot and after every opening. With open contacts and no load the page would say "closed" for about 37 s; with the charger running, until the wall power goes.
- **Fan behind the contactor: precharge fails.** 1.7 to 2.6 V across R911 never gets under the 1.0 V limit, and the self-test fails too.
- **One more wire that can hold the contactor closed** (pcb, 24 Dec, `lanes/pcb/bms/design/parts/gv14-driver.md` section 12): the fan's black lead is the coil's low side itself. Chafed or pinched against pack minus, it closes the contactor, and the board can't open it. Today only C04 and the coil's own lead carry that risk.
- pcb's other findings: with at least one good diode the release isn't slowed; with both shorted a coasting fan could hold the contactor in; a Schurter SPT 5x20 1 A time-lag fuse at the splice would open well before F201 (calculated).
- **It wouldn't raise the current limit anyway.** The firmware can't see whether a fan turns, and a failed fan is silent, so the limit has to hold without airflow with or without this change.

**If the temperature run shows that airflow is needed:** the feed may touch neither the coil's low side nor LOAD+. One idea, not worked out ⚠️: from the fused B+ through a thermal switch at the strap. A switch stuck closed would draw about 4 Ah a day from a pack that is off. A fan output with a speed signal on the next board version would also let the firmware see the fan.

The proposal as it was reviewed:

**Why:** the inverter's CN100 stops the fan in its power saving mode, so a DC-only load probably gets no airflow. At 175 A in a 25 °C room that is 112 °C at the hottest joint against 87 °C with the fan (docs/power-train.md).

**Proposal:** the fan across the contactor's coil. Its red lead, with a 1 A inline fuse (ops: a shorted fan must not blow F201, which would open the contactor under load) and two 1N4007 diodes in series, goes into the red solder sleeve of C04's coil splice, its black lead into the black sleeve. It runs whenever the contactor is closed.

| Check | Result |
|---|---|
| Board | no change: J4 pin 1 is B+ behind the 5 A fuse F201, pin 2 the switched low side (Q801, Q802, 100 V parts). No other output fits: +5 V feeds are too low for a 12 V fan |
| Fuse | coil pick-up 3.9 A for 75 ms plus fan 0.26 A max, under 5 A |
| Fan voltage | rated 10.8 to 13.2 V, starts at 7 V (Same Sky CFM-80CF). Pack 14.2 V at the end of a charge; two diodes at about 0.7 V each ⚠️ leave 12.8 V, 13.2 V at the 14.6 V limit, 10.6 V at a 12.0 V pack, just under its range |
| Coil | Sensata: "No external diodes should be added across the coil." These two point the other way: they block the opening kick, so the contactor opens as before. Without them the kick would reach the fan backwards |
| Sleeve | CWT-9002 takes 1250 to 3500 CMA; 22 AWG twice plus the fan's 26 AWG is about 1540. The GV14 lead's gauge is unconfirmed ⚠️: about 1914 if it is 20 AWG, 3477 if 16 AWG, both with the fan's own 26 AWG wire. With a rated tail the tail's gauge counts instead (harness, 24 Dec): 22 AWG tail 2300 / 2904 / 3863 for a 20 / 18 / 16 AWG GV14 lead, 24 AWG tail 2064 / 2668 / 3627. So a 22 AWG tail fits a 20 or 18 AWG lead; a 16 AWG lead needs another splice |
| Wire in the sleeve | TE's CWT-9002 drawing asks for wire rated ≥ 85 °C. **The fan's own leads are UL1007, 80 °C, so they may not go into the sleeve.** Both, black too, first join a short piece of ≥ 105 °C wire, and that piece goes into the sleeve |
| Draw | 0.17 A typical, 0.26 A max, about 2.2 W, only while the contactor is closed; the coil holds at 0.23 A |

**Alternatives, not chosen:** a tap behind the contactor with its own fuse (probably blocks precharge: 0.17 to 0.26 A through R911, 10 Ω, is 1.7 to 2.6 V, and `pack_core.c` wants LOAD+ within 1.0 V in 600 ms ⚠️ firmware to confirm; also two more rings on the power studs); a spare board output (none found); a thermal switch at the strap (one more part, whose failure is silent; saves only the 2.2 W).

**Open:** ⚠️ the fan's leads (300 ± 10 mm) probably need about 100 mm more, which the diode piece can give, route not drawn; ⚠️ the fan is then spliced to the bay and no longer unplugs; ⚠️ release time with a diode shorted; ⚠️ an open coil could look healthy to the board's coil sense, because the fan also pulls that line up; ⚠️ a failed fan is still silent, so 175 A must stay survivable without airflow.

**What it changes in the orders if accepted** (harness, 24 Dec): cable C09 as quoted (rev X, vendor buys the fan) drops out: USD 110.19 at NextPCB, USD 38.08 at PCBWay, both before shipping, no order placed. The fan (Same Sky CFM-8015CF-130-301), the fuse with its holder and the two 1N4007 then have to be bought. **To keep the hand work off the build night, a new C09 made by a vendor is preferred:** fan with fuse, diodes and two ≥ 105 °C tails already fitted, so only the two sleeve joints of C04 are left, which are made anyway. No quote for that yet.
