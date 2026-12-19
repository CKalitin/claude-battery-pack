# Design review, pass 10: mechanics + harness (2026-12-01)

Basis: git fce4cf6, then 2f1faba (docs only, landed during the review); STLs 04:58, wire paths 05:13; BMS md5 066c80a9; flex md5 a47a7700. Renders `01 02 04 06 08 10` are 05:17–05:39 and `05_top` 05:40. **`03_open` and `04_harness` (05:24, 05:27) still lack the fuses and the ESP32; `07_exploded` and `09_section` are 02:3x.** Read-only, no builds, no renders.
Labels: **[v]** measured/read by me (own point-to-triangle code on the STLs and wire paths, KiCad via pcbnew) · **[code]** · **[calc]** · **[img]** · est. · not checked. Scripts: `/tmp/chris-review/p10/`. Gaps are tube surface to part.

## 1. Verdict
**The CAD geometry is better than pass 7. The order package is not ready: 1 blocker (harness document), 7 majors, 11 minors.** Deleting the inline holders is right. But the B+ lead that replaced them runs unfused, untied and against the coax, and the 178 mm rule was checked on the CAD centreline, not on the length that would be ordered.

## 2. Findings
### BLOCKER (harness order only)
| # | Finding | Fix |
|---|---|---|
| **B1** | **harnesses.md H2b still says "CHASSIS: J3-4 → rear-plate ring". J203.4 is now LOAD+** (pin → F202 → LOAD_P) [v, pcbnew]. A vendor who builds from that row bolts LOAD+ to the shell: the pack stops floating, and one more fault is a short. 2f1faba edited the rows either side and left this one. The row above says J3-4 = LOAD+, so the table contradicts itself | H2b from = **H201 ring (M3)**, 22 AWG, 93 mm. Then regenerate §3 and all pin columns from the netlist, not by hand |

### MAJOR
| # | Finding | Fix |
|---|---|---|
| **M1** | **B+ lead chafe.** Unfused 18 AWG (MRBF 250 A only). **0.1 mm from the antenna coax** at (118, −16, 321); **0.4 mm from the LED bundle** (+5 V, GND) at (118, −25, 327); **0.6 mm from the GND lead** at (103, −44, 330) [v]. The coax braid is board GND, so worn B+ insulation there is a pack short through 18 AWG. **No tie on B+, LOAD+ or AC sense** (19 ties; none of the three is in any `mem`) [v]. Nearest chassis: lid **5.4 mm**; contactor can 7.9 (plastic); BMS edge 8.2. In a short fault the wire melts at I²t ≈ 56 kA²s, insulation goes at ≈ 12 kA²s [calc, Onderdonk]; whether the MRBF is faster is not checked | (1) They have to cross in plan (B+ goes rear-inboard, the coax goes to the front), so separate them in height: ≥ 5 mm at the crossing, the coax tied to the LED bundle on the far side. Don't move the coax to y > 0 at the +x edge: that is the 5191 lift-out. (2) Glass-silicone or PET braid sleeve over the full B+ lead. (3) One tie near (110, −44) on the straight into J3, B+ with LOAD+ only (both unfused positives), never with GND, LED or coax. (4) A check that fails when an **unfused** lead is < 3 mm from any other-net wire or metal |
| **M2** | **The 178 mm rule (W3) passes on the CAD length and fails on the order length.** 104 mm is the CAD centreline from the ring barrel; the board copper isn't counted. As modelled: 104 + 23 mm of board copper (J203.2 to F201's near tab, straight line [v, pcbnew]) = 127, fine. As ordered in §3b: **160 + 23 = 183 mm** [calc], over. AC sense: 170 ordered. The H2 row now says "order lengths are not set" while §3b sets them | Order B+ at **≤ 130 mm**, LOAD+ 85, AC sense 135 (state "length incl. ring"); define W3 as *ordered length + board copper to the fuse clip* |
| **M3** | **Flex in the CAD is not the flex on file.** `flex_outline17.json` 01:09; pcb's tabs changed 04:44. Outline difference **128.8 mm²**, all in the T2/T4 loops (legs 4 → 2 mm) [v]. Still R 4 in the model; ring stiffener is **1.3 mm** in tower17 and **0.2 mm FR4** in pcb's fab options [code]. With 0.2 the M3 × 6 tip stands ≈ 2.6 mm below the bar (1.5 with 1.3); the model's screw is drawn shorter than M3 × 6 [calc]. "0 interferences" doesn't cover the current flex | Import a47a7700, draw R 7, agree one stiffener thickness, use M3 × 5 if 0.2 |
| **M4** | **Spine: "free" in the sums, "taped with Kapton at 2–3 points" in pcb's locked table** (design.md §5) and v14-baseline. Free: T2/T4 see ±0.72, T1/T5 ±1.07 mm. If the spine is held still: T2 **2.14 mm → 2.7 %** edge strain, T1 2.49 → 1.0 % [calc]. This is the single assumption the strain result rests on, and the two owners state opposite things | One rule: **one tape point at T3 (x 0), nothing else**. Delete "2–3 points" in both documents |
| **M5** | **Tap contact under threadlocker.** With FR4 under the ring, current goes ring → screw head → **threads** → bar (pcb §3.5). torque.md says "threadlocker" on that screw; anaerobic locker is an insulator in the only sense path. FR4 + flex under an 0.6 N·m screw also relaxes | No locker. Serrated plated M3 (or Nord-Lock); retorque at 24 h; or open the ring's down-side copper onto the bar and remove the stiffener there |
| **M6** | **Torque table: the rod row can't be measured.** Front nuts are nylocs, rear are ISO 7042 all-metal prevailing-torque (tower17 l. 637) [code]. Their running torque is on the order of **1–3 N·m for M6** (est. from memory; ISO 2320 table not read), **above** the 0.9 N·m target: the wrench clicks before any preload. All-metal stainless nut on an A4-70 rod also galls. 0.9 itself is right for 736 N (K 0.2) [calc] | Set by **turn or compression**: snug, measure the stack, close to a stated length (or "running torque + 0.9"). Greased rod, one nut type. The swelling adds 7.5 kN per rod at EOL against 9.05 kN proof (83 %) [calc], so over-tightening matters |
| **M7** | **interface.md ("single source of truth") has the wrong J2 order**: "1 +5V, 2 NSS, 3 SCK, 4 MOSI, 5 GND, 6 MISO, 7 OC, 8 spare; ⚠️ Chris to confirm". Netlist: 1 +5V, 2 NC, **3 MISO, 4 SCK**, 5 GND, **6 NSS, 7 MOSI, 8 OC** [v], confirmed by Chris 2026-11-30. Chris solders this harness himself | Replace with the netlist |

### MINOR
| # | Finding | Label |
|---|---|---|
| m1 | Torque table: **B+ ring is on the foot-nut row; it is under the strap-top nut** (M8 stud, 5191). H2 calls for an **M6** ring (hole 4.3 r = M8 in CAD): an M6 ring does not go on an M8 stud. LOAD+ lists M10 / 3/8″ on an M8 stud (sloppy ring under a nut that carries 41 A) | v, code |
| m2 | Torque table misses: **node B** (P2 + P4), strap-top nut as its own row, **PE lug** (safety), charger TB, C13 cord clamps, relay screw, rod-nut type, BMS H201 vs nylon, inverter and charger case screws (**max penetration** into a MEAN WELL case), fan M3 into tapped plate | v |
| m3 | Cell pole M4, 2.0 N·m: preload 1.7–2.5 kN (K 0.3–0.2), 3.6 kN if greased (K 0.14). Al thread strip at 4.0 mm ≈ 2.1–3.0 kN for soft Al (τ 55–80) [calc]. **No margin, and grease would strip it.** "8 N·m anti-torsion" is the pole, not the thread. Use dry 1.5, calibrated driver, one test cell to failure. Void if Docan's M6 studs arrive (MB-5) | calc |
| m4 | Shunt thread "unconfirmed" in torque.md (and a "stops assembly" item). Chris: **M8, both** (2026-11-28). 5191/2151 7.5 and GV14 8 are sensible. The MRBF conflict ruling (weaker part governs) is right. SB175 honestly unknown | v |
| m5 | After a strap pull the **5191 stud stays live** and the B+ ring hangs loose on 104 mm beside it. README doesn't say park it (a boot or a dead post), nor that **F201 is dead only with the ring off**. LOAD+/F202 may hold inverter capacitor charge | code |
| m6 | B+ now taps **above** the strap: with strap out and the top nut back on, the BMS is live; the old foot tap was dead. Decide and write which is meant | code |
| m7 | Fuse swap, lid off: F201/F202 have 6.1 mm to the lid and **nothing above them** [v]. Coax passes 2.8 mm beside F201, 3.6 off J3's body, and **over the H202 head** (plan overlap 0.7, z 330) [v]. 4.5 mm between the two fuses: fingers no, plastic puller yes. Posts and the 5191 lift-out don't block. **Good**, once the coax moves | v |
| m8 | LOAD+: 1.8 mm from the contactor can and R/OD 1.7 at the ring; AC sense 0.3 mm from P1b, 3.6 from the shell, 4.4 from the lid; GND 0.4 from LED bundle, coil 1.7 from lid, coax 0.7 from the can | v |
| m9 | AC sense centreline is **inside P1a by 3.1 mm** (ALLOWed as "piggyback"). Same potential, so not a short; but the piggyback FASTON is not modelled and must fit 0.7 mm beside 85/86 | v, code |
| m10 | Service check still lists `fuseholder_bplus` / `fuseholder_load` as moved; step text still says "J2–J9", "Kapton" in step 5 (README: epoxy); `fan_4020` still sweeps in step 8 on an unproven lead | code |
| m11 | LED bundle still lies over the deck-2 screw (95.9, −26), plan overlap 2 mm; the other three deck-2 screws are clear (2.0–2.3) | v |

## 3. Pass 7 status
| # | Status | Evidence |
|---|---|---|
| B1 rods on LED board | **Fixed** in geometry: 3.00 rods, 4.00 nuts, real mesh line that fails < 2 [clearance.txt]. Copper keep-outs on the LED board: not checked | v |
| M1 diffuser DXF | **Fixed**: DXF 05:13; DFM_report has no FAIL/WARN. Web not re-measured | v |
| M2 SB175 | **Partly**: G10 plain Ø10.5 ✓; D side still unproven; `fasteners17` scope not rechecked | code |
| M3 deck 2 | **Partly**: mate directions fixed ✓ (J2, J4, J5, J8, C13); fan-in-sweep text ✓; service ties, coax and LED over screws ✗ | code, v |
| M4 slack, holders | **Holders gone ✓**; GV14 225 mm, five 150 loops **✗** | v |
| M5 flex CAD | Fixed at 01:09, **stale again 04:44** (M3). "Tape to the rear plate" in step 2 and one §2 line; the Assembly paragraph still says rear **end** plate | v |
| M6 GND fuse | **Partly**: text now says what isn't covered; still on the LED end, F1 not in CAD | doc |
| m2 epoxy | README yes, check text no | code |
| m4 bends note | Not changed; rule still centreline − (r − OD/2) | code |
| m5 ties | **Worse where it matters**: 19, B+ / LOAD+ / AC sense untied | v |
| m6 plug rooms | Unchanged: J3/J4 2.9, relay 85/86 0.7, PP45 0.8 | v |
| m7 washers | + to − **10.9**, 0.9 margin; Ø12.7 washers not adopted | v |
| m9 service list | Not fixed (m10) | code |
| m11 torque | **Done**, first version (M6, m1–m4); D50 row still missing? not checked | – |
| §4 looks: B+ hoop, AC label | Hoop gone ✓; motto, floating chassis end, flex not in any module picture ✗ | img |
| §7 false claims | + to −, LED gap, D-hole, SB height fixed; box 336.9 and others remain (§8) | v |

## 4. The eight leads under 3 × OD [v: re-ran]
| Lead | R/OD | Owner's verdict |
|---|---|---|
| **A2** mains, 1.3 | **Refuse.** Mains core strained at a crimp; self-inflicted dip at mid-run (41 of 90 mm). Straight up, longer |
| **P3** 41 A, 1.4 (8.4 mm) at the lug end | **Refuse.** Improved look, still a hairpin into the straight lug, side load on the stud joint. +25 mm |
| **LOAD+** 1.7 at the ring | **Refuse**: unfused lead bent hardest 7 mm from its ring, 1.8 mm from the can. Turn the ring 30–45° |
| P1a 1.7, P1b 1.9 | **Refuse as drawn**: they pull sideways on 6.3 mm FASTONs. P1b 275 mm over deck 2 is the real cause: move relay or use a 90° FASTON |
| LED 2.3 | Accept only if strain-relieved by the tie at 25 mm |
| P4 2.2, P2 2.4 | Accept in writing (fine-strand, 90° lug) |

## 5. Flex: R 7 plan and the independent beam check [calc, force method, clamped ends]
| Case | Doc | Mine |
|---|---|---|
| T2/T4, 4 mm legs, old, 0.72 mm | 1.8 % (1.5 before longer stiffener) | **1.86 %** (1.58), but **4.8 N/mm, not 7.5** |
| T2/T4, 2 mm legs, st 8.0 | 0.90 %, 0.4 N | **0.89 %, 0.43 N** (agree; PI only) |
| T1/T3/T5, 4 mm | 0.42 %, 0.45 N/mm | **0.43 %**, 0.28 N/mm |
| Spine ±0.72 / ±1.07 | tap mean 1.43 | agree: taps 0.36 / 0.71 / 1.43 / 2.14 / 2.49, symmetric about T3 |

Where I disagree:
- **Copper left out of the stiffness**: 0.5 + 0.2 + 0.25 mm × 35 µm in a 2 mm leg raises T2's force 0.43 → 1.1 N. Harmless, but the 0.4 N figure is low; copper strain ≈ 0.7 % (est. at the outer trace edge), not 0.9 %.
- **0.9 % is called fine without a fatigue number.** Cells breathe every cycle. Engelmaier at full 0.73 %: ≈ 1,200 cycles; at half ≈ 11,000; at a quarter > 500,000 [calc, RA copper, Df 0.2, ±×5]. So T2/T4 live or die on how much of the 2.85 mm is reversible, which nobody stated. ED copper (JLC's only choice at 1 oz) is worse.
- **T1/T3/T5 could also be 2 mm legs**: 0.22 % and 1/7 the force. Same part, fewer special cases (trace fit not checked).
- Buckling at 0.46 of 0.72 mm (their FE) means the strip leaves its plane: strain falls, but it can lift to the deck (8 mm air: ok est.) or rub the bar edge. Not simulated.
- Swell adds slack: spine moves 1.43 mm rearward. OK.

**R 7:** extra slack per bend 1.288, two bends **2.58 ✓** [calc]. Bend 1 inner face to deck-1 corner **2.46** ✓ (centre (−151.5, 219), corner (−156, 218.4)); straight after it 11.3 → **8.3** mm; after bend 2, 9.5 mm to the jog; the fan's top corner is off the flex in y. No stiffener or via in either bend zone [est. from design.md; not overlaid]. Copper strain 0.27 % (theirs, not redone). **OK, but not in CAD and no forming tool step in README**: form on the bench over Ø14, before step 1, with the two bend lines marked.

## 6. Action counts (my count, est. ± 15 %, lid off = 6 screws + J8 + swing lid on its loops; each fastener, plug, tie, or lug = 1)
| Job | Actions | Detail |
|---|---|---|
| BMS board | **≈ 20** | lid 7; J1–J7, U.FL 8; H201–H204 4 (chassis ring comes with H201); flex lever 1 |
| Inverter (deck 2 out, then off) | **≈ 43** | lid 7; 8 plugs/U.FL; CN500; H201 ring or rear nut; P3 and P4 nuts, P1b lug nut + relay 87; shelf ties 3; fan 4; deck 4; bench: BMS 4, plugs 3, inverter 4 |
| One cell | **≈ 95** | deck 2 module 31; bay: strap 2 nuts, 5191 M10, node A, P2, coil, 5 screws = 11; deck 1: C13, 7 = 8; front plate 7, LED plug, PE nut, trim ≈ 12; 4 hold-down from **below** the shell; bench: 5 taps, 16 pole screws, straps, 4 rear rod nuts, rails/tray ≈ 30 |

**Reached badly:** CN100, CN301 and PP45 (9–44 % seen) need the BMS off; the 4 module hold-downs need the pack on its side; relay 85/86 (0.7). **Not reachable in place:** flange-bolt heads M8/M10 under the straps, only held by serrations and Kapton.

## 7. Parts per function: cut candidates
| Part | Function | Why it can go |
|---|---|---|
| Feet trims (4) | nothing a stick-on sole doesn't | + step 4b |
| Shelf ties holding P1b + GND | one tie for three owners | tie only P3 on deck 2 |
| Second PE lead | same node as the first | one ring, jumper at the inlet |
| GV14 225 mm slack | – | vendor cut to 200 |
| T1/T3/T5 4 mm legs | – | 2 mm like T2/T4 |
| 4 LED spacers | 3 mm gap | captive PEM or molded rib |

## 8. Documents vs CAD / netlist
| Where | Says | Reality |
|---|---|---|
| harnesses H2b | J3-4 CHASSIS | LOAD+ (B1) |
| interface J2 | old order | netlist (M7) |
| interface §4a | "+ 40 mm holder" ×3; J3 B+ 116, LOAD+ 120, AC 88 | 104, 67, 119; no holder |
| interface taps | B+ = in-bar after the fuse | strap-top ring |
| harnesses H3–H4, §3 table, T6 | J9 NTC, J3–J9 branches, "B+ under foot" | J9 gone; strap-top |
| harnesses §3a | "regenerate drawings" | `harness-drawings/` are still preCAD |
| harnesses §3b | two identical "Regenerated" lines; LOAD+ holder moved 14 mm | – |
| README | box **336.9** × 170.8 (result table: 341.2); rear plate 9.75 **and** 7.95 (interface)  | fix 336.9, 7.95 |
| budget.md | header table [SCS price], fan_spacer, g10_floor/frame/bridge, flex $40 | bom [SCS price]; flex quoted 101–282 |
| flex doc §2 | "taped to the rear end plate" (Assembly) vs rear plate (table) | one |
| flex doc §4, requests row | 12 of 26 | 8 of 23 |
| assembly-check | step 13 "J2–J9" | no J9 |
| decisions | D23 "2 A ATM inline at each tap" | superseded, not marked |
| power-train §9 | 2 A ATM at the copper end | 2 A on the BMS |

## 9. Embarrassing at a Tesla interview
1. A harness table that bolts LOAD+ to the chassis, in the file a vendor would build from.
2. An unfused pack lead resting on the antenna coax, untied, in a pack whose taste rule quotes the one un-zip-tied motor wire.
(Third: WE WILL WIN still unreadable, and the new feature, the flex, is in no module picture. The rendered chassis lead ends in mid-air in `05_top`.)

**Would impress:** cassette exploded, hex pockets, fuses beside J3 with a clear lift-out, the honesty of "Unknowns that stop assembly".

**Not checked:** real SB175, vents outline, piggyback FASTON height, NPB/NTS terminal positions, LED copper keep-outs, buckling, cycle amplitude, ISO 2320 values, Eaton/Blue Sea sheets (repo says unopened), any new CAD run.
