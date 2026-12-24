# Review: power path, protection and electrical safety (v17 option D, 24 Dec 2026)

## 1. Verdict
**No BLOCKER for the parts order in this scope. 5 MAJOR: four are missing or conflicting build steps, one is a wrong fault-current basis for the main fuse. Clear M1 to M4 before the cells are joined or mains is connected.**

Read only. Calculations are hand formulas on the DXF and STL geometry; nothing was measured. ⚠️ marks my assumptions.

## 2. Findings

### BLOCKER
None found.

### MAJOR

**M1. No build step sets the charger to 14.2 V, 2-stage. CONFIRMED.**
- Where: `spec/interface.md:9` and `:20` require it. `versions/v17-option-d/README.md` step 2 fits the charger and never mentions it. A search of the README, `spec/` and `docs/` finds the requirement but no step.
- Evidence: MEAN WELL's NPB-360 sheet (2026-07-06) gives the factory default as 3-stage, 14.4 V boost, 13.8 V float. In 2-stage mode the default is 13.8 V. So both settings are needed: the DIP alone leaves 13.8 V.
  - At 14.4 V the mean cell is 3.60 V. The firmware opens the contactor on a cell at 3.65 V for 2 s and latches, so 50 mV of imbalance can end a charge in a fault.
  - At 13.8 V the pack never reaches the firmware's "full" level of 14.1 V.
  - The charger's own limit is also the last one left if both the relay and the contactor weld.
- The charger then sits under deck 2, the inverter and the BMS board.
- Fix: one line in step 2, on the bench: DIP to 2-stage, output voltage set to 14.2 V with a meter, voltage written down.

**M2. No instruction for working on live, unfused cell copper. CONFIRMED (missing text).**
- Where: README steps 0c, 1, 2, 7 and 8. A search of the repo's documents for insulated tools, insulated wrench, jewellery, rings off and gloves finds nothing for the build.
- Evidence: once the three series bars are on, about 13.2 V is live on bare copper with no fuse before it. My estimate for a spanner across the module ends is about 13.3 V / 0.84 mΩ = 16 kA. In step 2 both pack bars are laid loose on live studs as a dry fit.
- The rest of the order is sound: with the Z-strap out, everything after the 5191 stud is dead, and the strap goes on last (step 15).
- Fix, words only: before step 0c, take off rings and watch, wear eye protection, tape every tool to its tip, keep the bars not being worked on covered with the Mylar cap or a G10 sheet, and fit one bar at a time.

**M3. The mains instructions conflict, and the safety tests are not numbered steps. CONFIRMED.**
- Where: README lines 181, 183 and 184 hold three lid-wiring orders. Line 181 (IDC outlet, ≥ 10 MΩ) and line 183 (vendor-built) are superseded. Line 184 holds the current tests (5) and (6), under "Open items". Step 17 does not call them.
- Evidence of conflict: insulation ≥ 10 MΩ against ≥ 100 MΩ; earth bond at 1 A against ≥ 10 A for 60 s (step 16, `docs/enclosure.md:92`).
- Not in any step: line and neutral the right way round, inlet to C13 and CN500 to outlet. Chris solders and crimps these himself, and the vendor's 1,500 V test is gone.
- Fix: delete lines 181 and 183. Move tests (5) and (6) into step 17 before the plugs go on, with one bond current (≥ 10 A) and one insulation limit (≥ 100 MΩ at 500 V DC). Add an L, N and G pin-to-pin check. No mains until all are written down.
- The insulation tester is on the shopping line in `lanes/main-battery/HANDOFF.md:24`, but not in the BOM or the tool table.

**M4. The inverter's neutral-to-earth state is assumed, and no GFCI follows from that assumption. PLAUSIBLE.**
- Where: `docs/lid-parts.md:73`: "a GFCI is not needed: inverter output is floating ⚠️ (check NTS-400P output earthing)". The check is still open.
- Evidence: neither the NTS-400P sheet nor MEAN WELL's NTS/NTU manual (Ver 12, 2026-03) says whether N is tied to FG on this model. The manual's section 3.6 asks for an external GFCI for UL458 use, naming the 2200 and 3200 terminal-block models. The FG-to-DC reading of about 6 MΩ does not answer this.
- Why it matters: if both poles float, one touch gives only leakage current and a GFCI adds little. If N is tied to FG, a touch from L to any earthed metal is a full 120 V shock and only a GFCI would trip.
- Fix, no part: with the inverter unpowered and unplugged, measure CN500 pin 6 (L) to pin 1 (FG) and pin 4 (N) to pin 1. Then powered from a bench 12 V supply, read AC volts L to FG and N to FG.
  - Both open, and roughly equal volts: floating, keep the design.
  - N at 0 Ω to FG: use a GFCI outlet or a plug-in GFCI adaptor before anyone uses the outlet.
- This can change the outlet part, so do it before the lid is cut if possible.

**M5. The main fuse's 1.45× margin is not supported close to the fuse. Wrong basis CONFIRMED; exceeding the rating PLAUSIBLE.**
- Where: `docs/fuses.md` R1 and section 7; `docs/power-train.md:22` and `:133`; `docs/contactor-mounting.md:23`.
- Evidence: the 5.0–6.9 kA figure comes from `docs/v14-design-review.md:57-65`, for the old **8S1P** pack: 8 × 3.3 V / 5.26 mΩ, including a contactor and a shunt. It was carried over to 4S2P, where the cells are 4 × 0.32 / 2 = 0.64 mΩ instead of 2.56 mΩ.

| Bolted fault, 4S2P | Loop resistance | Current: best estimate | Range |
|---|---|---|---|
| At the SB175 terminals (through contactor and shunt) | 1.89 mΩ | **7.0 kA** | 4.6–9.1 kA |
| With 0.5 m of 1/0 cable pair on the SB175 | 2.2 mΩ | 6.0 kA | 4.2–7.5 kA |
| 5191 stud, Z-strap or contactor input to pack − | 1.15 mΩ | **11.6 kA** | 6.8–16 kA |

- The rating is 10 kA at 14 V DC (Blue Sea family listing). The old number is about right at the SB175, by coincidence. It is not right just behind the fuse.
- Assumptions ⚠️: 5–50 µΩ per bolted joint, 0.15–0.35 mΩ for the fuse, cell resistance from 0.27 mΩ to 1.5 × 0.37 mΩ. Cells under a dead short usually give less than their 1 kHz resistance suggests, so the high end is conservative.
- Physical chance is low: the Z-strap and pack − are about 190 mm apart, and each is at least 7.6 mm from chassis metal. It takes a long tool, or two faults to the chassis.
- Fix: no fuse change; Class T does not fit. Correct the figures in the three documents. Sleeve the straight run of the Z-strap (heat shrink, contact faces bare) and tape the exposed top of `bus_mod_in`. Record in `docs/fuses.md` that this section relies on insulation, not on the fuse rating.
- The contactor's survival at 7 kA stays unproven, as the repo already says (E3). Sensata's carry chart ends at 2,000 A for about 25 s. After any main-fuse blow, replace the contactor or test it for welding.

### MINOR

1. **Both 2151 fuse labels point at the same fuse. CONFIRMED.** `cad/render_tower17_plain.py:46-47` (uncommitted edit) gives "30 A charger fuse" and "50 A inverter fuse" the same part, `bs2151_fuse_0_body`. That is the inner fuse at x 45.2, the 50 A one. Change the charger label to `bs2151_fuse_1_body` before any render is used as a build picture. `cad/export_web17.py:96-99` is right.
2. **Stale fuse positions in a comment.** `cad/bay17.py:33` says "x 45.2 (charger) and 71.4 (inverter)"; it is the other way round. Same order in the docstring, line 4.
3. **Inverter switches are not in any step. CONFIRMED.** The factory setting is 110 V, 60 Hz, saving mode off. `spec/interface.md:22` wants 120 V with SW4 on. For 120 V, SW1 and SW2 go on. Without it the idle draw is about 10 W instead of 1.2 W. Add to step 9 before the BMS board covers it.
4. **SB175 polarity check is only under "Open items"** (README line 143). The housing can go on turned 180°, which swaps + and − against its marks. Make it a numbered check after step 15 with the contactor closed: meter on the contacts, then label the lid.
5. **A reversed source on the SB175 with the contactor closed** puts about 26.6 V round the loop. The MRBF is rated 5 kA at 32 V, not 10 kA, and I estimate 5–9 kA from a similar battery. PLAUSIBLE. The meter check in item 4 is the control; add "never connect another battery here" to the lid label.
6. **LOAD+ is blind when the 50 A fuse is blown.** The tap is on the inverter stud, after the fuse. Precharge then charges only the inverter side, and the contactor closes on an SB175 rail that was never precharged. The weld check also reads the wrong side. Harmless with a plain load, but a large capacitor on the SB175 would get full inrush. No hardware change: have the firmware warn when the inverter is on and draws 0 A. The fuse swap did not cause this.
7. **`docs/torque.md` contradicts itself and the build steps.**
   - Cell nuts: 1.5 N·m in the table, 4 N·m in the audit note and README step 0c. Use 4 N·m; EVE's pole limit is 6 N·m and Docan publishes nothing ⚠️.
   - SB175 studs: "unknown, stops assembly", but `docs/maker-rules.md:91` has Anderson's 70 in-lb (7.9 N·m). README step 5 gives no value. Put 7.9 N·m in both.
8. **`docs/fuses.md` R4 still says 6 AWG for the inverter branch.** It is now two 10 AWG wires per pole.
9. **Cell nuts sit on a split washer over a slot.** The washer covers about 42 mm² of copper. At 4 N·m that is 79–106 MPa, which copper takes. Keep the torque stripe and check all 16 joints with a millivolt reading at the first 175 A run.
10. **The 4–10 N·m torque wrench** is on the handoff shopping line, but not in the tool table of `docs/hardware-bom.md` (T1–T8 stop at 5.0 N·m). About a dozen power joints need 7.5–8.5 N·m.

## 3. Checks

### Fuse swap (50 A inner, 30 A outer)
| Place | Result |
|---|---|
| bay17 stud constants, harness17 leads, assembly_v17, toolpaths17, export_web17 | PASS |
| README steps 6, 12a, 13; dashboard-model.md; harnesses.md P1b and P3 rows | PASS |
| LOAD+ on the 50 A stud: README step 13, harness17, assembly_v17 | PASS |
| Lugs: PN10-56R-D on both studs, two plus the LOAD+ ring on the inverter stud | PASS |
| Cable sheets: name the studs by function only | PASS, no conflict |
| Render labels; bay17 comment | **FAIL**, minor 1 and 2 |

### Conductors
Rise is for still air at 10 W/m²K with no cooling into the joints, so it is on the high side.

| Item | Section | 175 A | 216 A (175 A + 41 A) | Result |
|---|---|---|---|---|
| Z-strap, 15 mm wide | 47.6 mm² | 3.7 A/mm², 38 K | 4.5 A/mm², 57 K | PASS, warmest bar; watch it in the 175 A run |
| Contactor input bar, 18.7 mm | 59 mm² | 3.0, 25 K | 3.6, 38 K | PASS |
| − rail, 19 mm | 60 mm² | 2.9, 24 K | 3.6, 37 K | PASS |
| + rail, 20 mm | 64 mm² | 2.8, 22 K | 3.4, 34 K | PASS |
| − riser, 22.5 mm | 71 mm² | 2.5, 18 K | 3.0, 27 K | PASS |
| Series bar at a 6.6 mm slot | 58 mm² | 3.0, 26 K | 3.7, 39 K | PASS |
| All bars, 300 A for 30 s | | | 3–7 K added | PASS |

| Item | My number | Limit and source | Result |
|---|---|---|---|
| Drop, cells to SB175, without cell resistance | 0.22 V at 175 A, 0.27 V at 216 A | none set | Information; includes assumed joints |
| Contactor loss | 9–12 W at 175 A, 14–19 W at 216 A | 0.3–0.4 mΩ, Sensata | PASS |
| Contactor continuous | 216 A | 350 A on 2/0, Sensata | PASS; the bars are 59 mm² against 67 mm² for 2/0 |
| Contactor break | firmware holds the trip below 400 A | chart ends at 400 A | PASS |
| Contactor coil | 10.0–14.6 V supply | pick-up 8 V, maximum 16 V | PASS |
| SB175 | 175 A | 175 A rating, firmware limit | PASS, no margin |
| Inverter input | 35 A at 12.8 V, 45 A at 10.0 V, 53 A for 10 s at 600 W | 50 A fuse; 2 × 40 A internal; 45 A a contact | PASS with two wires a pole |
| 10 AWG inverter pair | 22.5 A each, about 24 mV a pole at 0.3 m | MEAN WELL table: 6 to 10 mm²; pair is 10.5 mm² | PASS |
| Uneven − wires (different lengths) | about 60 / 40 split, 27 A in the short one | 40 A internal fuse, 45 A contact | PASS |
| 10 AWG charger leads | 20 A, 1.4 W/m | 30 A fuse | PASS |
| Strap foot M6 | 0.96 A/mm² at 216 A | no maker value | NOT CHECKED, bench test already planned |
| Cable lengths C06, C09, C13, C14, C16 | | | NOT CHECKED, routes in flux |

### Fuses and unfused lengths
| Item | My number | Limit and source | Result |
|---|---|---|---|
| 250 A at 300 A for 30 s | 120 % | about 10 s at 200 %, hours near 100 %, Blue Sea curve | PASS |
| 250 A interrupting | 7.0 kA at SB175, 11.6 kA behind the fuse | 10 kA at 14 V | PASS / **FAIL**, M5 |
| 14.6 V against the 14 V rating point | 4 % over, only while charging | Blue Sea | Accepted in the repo |
| 250 A against 50 A and 30 A | same family, energy ratio about 25:1 and 69:1 | selective above 10:1 ⚠️ rule of thumb | PASS |
| 50 A against the inverter's 2 × 40 A | internal curves not published | | NOT CHECKED; either one opens safely |
| 10 AWG against 50 A fuse | wire 366 kA²s, fuse at most 18 kA²s at 300 A | adiabatic, 160 °C | PASS |
| Board fuses F201 (5 A), F202 (2 A) | about 1.1 kA at 13.3 V | 1,500 A at 150 and 300 V DC, Schurter | PASS |
| B+ tap to F201 | 175 mm | 178 mm repo rule | PASS, 3 mm spare: do not cut long |
| LOAD+ tap to F202 | 141 mm | 178 mm | PASS |
| AC-sense wire, 22 AWG | about 150 mm at most | 178 mm | PASS |

### Single failures
| Failure | What happens | Result |
|---|---|---|
| 50 A fuse blown | inverter dead; LOAD+ no longer sees the rail | Minor 6 |
| 30 A fuse blown | no charging; nothing back-feeds | PASS |
| Contactor welded | firmware sees LOAD+ high or current while open; charger relay still stops charging; charger limit is the last one | PASS if M1 is done |
| Charger relay stuck closed | firmware opens the contactor at 3.65 V a cell. SB175 stays live from the charger until mains is unplugged. At most 0.26 A reaches the cells through the precharge path | PASS, say so in the user notes |
| Both welded | charger voltage is the only limit | Needs M1 |
| Sense wire open, or BMS off | contactor and relay both drop out | PASS by specification, not tested |
| K1101 not fitted | inverter starts during precharge, so the contactor will not close | PASS, fails safe; hand-fit it |
| Mating plug reversed | contactor open: inverter's internal fuses blow. Closed: minor 5 | Meter check |
| Precharge into a short | 14.6² / 10 Ω = 21 W for 0.5 s | PASS by repo specification |
| AC in and AC out together | charger 20 A offsets part of the inverter's 41 A | PASS |
| Charger plugged into the pack's own outlet | about 343 W, under 400 W; the pack slowly drains | PASS, harmless |

### Mains
| Item | My number | Limit and source | Result |
|---|---|---|---|
| Inlet and 18 AWG wire | 4.5 A at 115 V | Schurter 10 A class; same as an appliance cord | PASS |
| Inlet fuse | none | building breaker and the charger's own fuse | PASS as an appliance-style input; no part to add |
| Outlet | 3.3 A | 15 A, Qualtek | PASS |
| Earth path through the coat | inlet, lid stud, front stud, body B, rear plate, body A, all on bare PEM threads | ≤ 0.1 Ω, `docs/enclosure.md` | PASS on paper; the bench test decides |
| Mains to low-voltage copper | 6.4 mm (logged) | 6 mm | NOT RECOMPUTED; my run timed out |
| + to − copper | **10.8 mm** (mine, from the STLs) | 10 mm | PASS, matches the log |
| Pack copper to chassis | 7.6 mm (logged) | 7 mm | NOT RECOMPUTED |
| Neutral-to-earth bond | not published | | **NOT CHECKED**, M4 |

### Torque
| Joint | Build value | Maker's limit | Result |
|---|---|---|---|
| Blue Sea studs | 7.5 N·m | 8.47 N·m | PASS |
| Contactor M8 | 8 N·m | 10 N·m | PASS |
| SB175 ¼-20 | none in step 5 | 7.9 N·m | **FAIL**, minor 7 |
| Cell nuts | 4 N·m | 6 N·m pole (EVE), nut not published | PASS ⚠️ |
| − rail M4 (second inverter −) | 1.2 N·m | none | NOT CHECKED, estimate; do the 20 N pull |
| Charger terminals | snug, 20 N pull | not published | PASS as a method |
| Shunt M8, strap foot M6 | 8 N·m | none | NOT CHECKED |

## 4. Node list
| Node | What is on it |
|---|---|
| Pack − | cell − posts, `bus_pack_neg`, shunt node A (M8), board GND ring |
| Load − | shunt node B (M8) with charger − ring (bottom) and inverter − lower ring (top); `bus_mod_neg`; M4 thread in the rail with inverter − upper ring; SB175 − |
| Pack +, unfused | cell + posts, `bus_pack_pos`, 5191 M10 mount, underside of the 250 A fuse |
| B+, after 250 A | 5191 M8 stud, B+ tap ring (to J3-2, F201 5 A), Z-strap, foot M6, `bus_mod_in`, contactor A1; relay coil pin 86 through the board |
| LOAD rail | contactor A2, `bus_mod_pos`, SB175 +, 2151 M10 mount |
| Inverter + | 50 A fuse, inner 2151 stud: two 10 AWG rings and the LOAD+ ring (to J3-4, F202 2 A, precharge and sense) |
| Charger + | 30 A fuse, outer 2151 stud, relay pin 87; pin 30 to charger V+ with the AC-sense wire |
| AC in | Schurter inlet L and N, C15, C13 plug, charger |
| AC out | inverter CN500 pin 6 (L) and pin 4 (N), C16, Qualtek outlet |
| Protective earth | inlet PE, outlet G, charger PE and CN500 pin 1, joined at the lid stud and outlet G lug; one lead to the front stud, then body B, rear plate, body A |
| Chassis reference | BMS H201 to the rear-plate bond nut; pack floats, watched by the insulation monitor |

## 5. Sources and limits
- Makers' documents read: MEAN WELL NTS-400P (2026-03-26), NPB-360 (2026-07-06), NTS/NTU manual Ver 12; Sensata GV14 (2022); EVE LF105 rev E; Schurter SPT 5 × 20; Blue Sea 250 A curve image.
- The 10 kA at 14 V, 5 kA at 32 V rating came from web search summaries of Blue Sea and reseller pages; I did not open Blue Sea's own page.
- `docs/reviews/2026-12-24-final-build.md` was read after my checks. Its tester and torque-wrench points overlap M3 and minor 10; both are now on the shopping line.
- My clearance script finished only the + to − part. No Blue Sea, Anderson or Schurter part was measured.
