# Sense-flex tail (tail 3 live since 2026-12-02; tail 2 was live 2026-12-01)

**Current (Update 2, at the end): fan box y −40..40; tail on the +y lane, y 57.88..67.12; corners 106°; 9.25 mm strip; neutral z 203.05 / 324.05; slack 2.6; centreline 273.2 mm; area 2542 mm²; box 454.5 × 110.7 mm. Everything between here and Update 2 is history.** main-battery tag v17-layoutA-clean uses it.

Independent review 2026-12-01 (flex2 md5 45721d37): no design blocker. Nets, taps, drill and DRC re-derived (0 / 0). Open:
- B1: closed 2026-12-01: adopted, gates OK, fab set plotted. Cart items are still the old flex.
- M1: the slack isn't modelled; it may bow onto the rear plate (estimate). With main-battery.
- M2: neck times at 0.10 mm, 3.3 V: 32 / 45 / 65 / 84 ms, inside 100 ms. **At 0.12 mm (our own allowance) T4-T5 is 121 ms, and at 2.5 V two miss (114 / 146 ms at 0.10).** So the target holds at nominal 3.3 V with the neck ≤ 0.108 mm only. Onderdonk, adiabatic.
- M3 (F1-F5 are not fitted today, so only if they are ever fitted): chip-fuse fallback at 2.5 V on T4-T5: 1.062 A against a 1.0 A guaranteed opening, and 0.98 A at about 30 µm copper. Not guaranteed below about 2.7 V.
- m1 no stiffener thickness in fab/README (J201 needs 0.30 ± 0.05 total); m2 the 3.5 mm insertion depth is a placeholder; m4 ear and tab roots R 0.5, want R 1.
- Not checked: real fan, physical fit or forming, FH12 insertion, 0.10 mm at any fab, strip width 9.25.


Request: Chris via main-battery, 2026-12-01: "You don't have to move the orange fan off to the side. Keep it in line with charger and inverter and coordinate with PCB to change flex dimensions".
Nothing live changed. Files: `tail2.json` / `tail2.dxf` / `tail2.svg` (outline), `flex2.kicad_pcb` (routed copy), `drc.rpt`, `flat.png`, `path3d.png`.
Scripts are copies made to run in one folder under the names `tail.py`, `flex_gen.py`, `tail.json`, `flex.kicad_pcb` (they were run in `~/pcb-work/flexfan`; rename to re-run; `res.py` also needs the live board and tail.json in `old/`).

![flat pattern](flat.png)
![3D path](path3d.png)

## Result: it fits, with one change to the suggested path
**The sideways move is made flat under deck 1, before bend 1, not in the vertical plane.** In the vertical plane it needs centre height z 217.5 + 10 and edge z 231.5 (90° corner, R 10, R 7 bend ends at z 217.5). The limit was z 225 and the fan starts at z 230. So that version fails by 6.5 mm.
The flat S has two 102° corners (the run leans back 12°), so it fits between the fixed spine end (x -135) and bend 1 (x -151.85) with R 10.

| | Live | Tail 2 |
|---|---|---|
| Centreline to the tip [mm] | 198.8 | **300.5** |
| Tail outline area [mm²] | 1621 | **2435** |
| Whole flex bounding box [mm] | 446.5 x 86.0 | **445.3 x 86.0** (KiCad box incl. line width) |
| Bends, inside radius [mm] | R 4 pattern, formed at R 7 (2.6 mm slack, main-battery) | R 7 in the pattern, neutral 7.15 |
| Bend lines U [mm] | 19.50...26.02, 131.52...138.04 | **1: 16.85...28.08; 2: 128.18...139.41** |
| Corner radius, centreline [mm] | 10 | 10 (inside edge 6) |
| Slack [mm] | 2.6 | **0.6** (`SLACK`; each extra 1 mm adds 1 mm to the box) |

Straight: 0.8 after the spine end, 3.26 before bend 1, 3.85 after bend 2, 13.0 before the neck. Neutral planes z 210.35 / 324.15, vertical run x -159.0 (envelope -159.15...-158.85), y -43...-35. Tip, ears, tab, neck, PI stiffener at J201, marks, spine, taps: code unchanged. One piece, no hole.

## 3D check (`check3d.py`)
Strip edge + 0.4 x 0.2 mm grid on both faces, mapped by the exact unroll; measured against the 80 mm fan box and every mesh in main-battery `cad/out_tower17/stl` (read 2026-12-01 17:1x; main-battery was running a rebuild then, so the meshes may be mixed ages ⚠️; the old 40 mm fan, its screws and the old flex left out). Nominal positions, no movement or tolerance. The 0.6 mm slack is spread along the vertical run, not bowed.

| Closest to | Gap [mm] | |
|---|---|---|
| 80 mm fan box | **6.0** | rule 5 |
| deck 1 rear edge, in bend 1 | **2.3** | at z 214 |
| screws_bay_bot head (x -136, y -30) | **2.4** | above the flat S |
| screws_d2_bot head (x -145, y -16) | 2.8 | above the flat S |
| screws_term | 5.0 | below |
| rear plate | 6.6 | |
| bus_pack_neg / bus_A | 7.5 / 7.5 | |
| bay plate / shunt bar / h2b wire | 8.9 / 9.9 / 8.5 | |
| push button / plug J8 | 9.8 / 9.8 | |
| w_h4_btn and its tie | **0: crosses the shelf at (-140, -1...-4, 324)** | has to move |
| J201 header, bms_pcb | mating contact; 1.1 | as today |

Not covered: real fan screws, nuts, lead and guard (only the box was given), movement of the spine, assembly order, hand forming.

## Routing
Same lanes, widths, order; concentric offsets. `kicad-cli pcb drc --severity-all`: **0 violations, 0 unconnected, 0 footprint errors**. Vias or B.Cu at x < -135: 0 (res.py; the same test as gates.sh). gates.sh itself was not run on the copy.

## Electrical effect (calculated, 20 °C, 35 µm, 1.72e-8 ohm m)
| Net | Extra length [mm] | Extra R [ohm] | Extra drop |
|---|---|---|---|
| CELL0-4, 0.50 mm | 101.7 | **0.100** each (totals 0.41 / 0.41 / 0.52 / 0.56 / 0.63) | **10 mV at 0.1 A**, 6.6 mV at 66 mA |
| NTC1-5, 0.20 mm | 101.7 | 0.25 | 16 µV at 65 µA |
| GND 0.40 mm; GND6 0.20 | 101.7 | 0.125; 0.25 | < 0.1 mV |

**The task said the neck time would be unaffected. That holds only for a short at the rings.** The neck copper is unchanged, but a short at J201 is limited by trace resistance, and the loop gains 0.20 ohm. Same adiabatic method as design.md 5b (3.3 V, Onderdonk, 0.10 x 35 µm ⚠️):

| Pair | Loop before -> after [ohm] | Current [A] | Melt before -> after [ms] |
|---|---|---|---|
| T1-T2 | 0.65 -> 0.85 | 5.1 -> 3.9 | 40 -> 68 |
| T2-T3 | 0.75 -> 0.95 | 4.4 -> 3.5 | 54 -> 86 |
| T3-T4 | 0.90 -> 1.10 | 3.7 -> 3.0 | 77 -> **115** |
| T4-T5 | 1.01 -> 1.21 | 3.3 -> 2.7 | 97 -> **139** |

Two pairs miss main-battery's 100 ms target (T4-T5 had 3 ms margin before). Currents at 2.7 A and up stay above the neck's 1.24 A for 100 K, so this calculation still has them opening, later.
Chip-fuse fallback (0.5 A, opens < 5 s at 1.0 A): T4-T5 one-cell short at 3.2 V 1.28 -> 1.19 A, still above 2x. At 2.5 V 1.00 -> **0.93 A**, T3-T4 about 0.96 A: below the guaranteed point.

**What would restore it:** tap lanes 0.75 mm in the tail instead of 0.50 (0.298 -> 0.199 ohm, as today) makes the strip 9.25 mm wide. The -y lane takes it (y -43.6...-34.4, 5.4 to the fan). Not drawn: the brief fixed 8 mm.

## Bends
Same numbers as design.md 5d/7 (not recomputed from moduli): copper strain scales as 1/(R + 0.08): 0.46 % at R 4 -> **0.27 % at R 7**. Still two bends, each static. The in-plane corners are cut, so no bending strain by design; twist from spine movement is not modelled.

## Panel and cost
- 445.3 x 86.0 is inside the 446.5 x 86 that NextPCB's form accepted. That is one accepted size; their limit was not read.
- Questions for a re-quote (nothing quoted or uploaded): does 814 mm² more flex in the same rectangle change the price; does a price change come with a larger slack.
- The existing JLCPCB and NextPCB cart items hold the old Gerbers.
- **Hours, my estimate:** coupon (stiffness: an 8 mm strip with the S and both R 7 bends, formed on a 14 mm rod, continuity and plug-in check) about 2 h to lay out and write up, 2 h bench, plus fab time; independent review about 2 h, plus 1 h of fixes.

## main-battery to confirm
1. Button lead w_h4_btn and its tie off the shelf: x -149...-106, y -44...32, z 322...326; the cross-run is x -142...-134.
2. Deck 1 edge 2.3 mm in bend 1 and the 2.4 / 2.8 mm to the screw heads above the flat S: accept, or cap / tape them; whether the d2 posts at (-150, -17) and bay standoffs at (-135, -27) are in their final places.
3. The real 80 mm fan with screws, nuts, lead and guard at y -35; rear-plate screws in the lane.
4. P2 wire and relay: the mesh scan shows no relay part or w_p2 within 12 mm of this route; confirm both stay off the -y lane.
5. Space outside the given boxes: bend 1 and flat S (x -135...-159, y -43...21, z 210...218) and bend 2 (x -159...-149, y -43...-35, z 317...324).
6. Assembly: the S lies on the cell tops before deck 1 goes on, the tail held back over the rear edge. Is the spare 0.6 mm enough (was 2.6)?
7. The 100 ms target: accept 139 ms, or widen the strip to 9.25 mm.

## Sources
Lane, fan and shelf boxes: main-battery, 2026-12-01 (bounding-box scan, not a full run). Live outline and lanes: `../tail.py`, `../flex_gen.py`. Neck and fuse method: `../design.md` 5a, 5b, 7, 8. Insertion depth 3.5 is still the old placeholder ⚠️.

## Update 2026-12-01, 17:30 UTC (lead, at main-battery's request; supersedes the numbers above)
- Neutral planes now **z 203.05 / 324.05** (main-battery: v16-lite; 210.35 above was wrong, source not found; the live tail is 5.9 mm short for v16-lite too). Slack 2.6 mm, strip 9.25 mm wide in the tail (lane y -43.62...-34.38, **5.38 mm to the fan box**), spine still 8 mm.
- Tail taps 0.85 mm (taper from the spine's 0.50 over the first 26 mm; NTC and GND lanes unchanged, gaps 0.25): DRC 0 / 0 unconnected. Loop resistance and scaled adiabatic neck times (design.md 5b method, `neck_time.py`): **T1-T2 40 -> 39, T2-T3 54 -> 53, T3-T4 77 -> 76, T4-T5 97 -> 96 ms** (estimate scaled from the recorded times, not measured).
- Centreline 309.7 mm, flat x 199.5, tail area 2880 mm2, whole flex 454.5 x 86.2 mm (446.5 x 86.0 live). Re-quote needed at NextPCB; the price was not re-read.
- Mesh check (`check3d.py`, STL ages mixed): the flat S passes **0.2 mm above bus_A and bus_pack_neg** (x -135.8, y 21; x -140.2, y -40.8); the button lead still crosses the shelf at z 324. **main-battery to confirm or move them.**
- Not done: real fan screws and lead, assembly order, bend and flap test, coupon, independent review.

## Update 2 (fan centred at y 0, box y -40...40; supersedes Update 1's lane and the numbers above)
- Tail on **+y**: lane centre y 62.5, strip y 57.88...67.12, vertical x -159.0 (16.1 mm to the fan box, 2.85 mm to the relay body, relay bracket and deck 1 edge). The -y lane fails: so_deck1 (y -58.5...-51.5) sits in the strip.
- S corner **106 deg**: straight before bend 1 2.56 mm, so_deck1 2.8 mm away. (110 deg gave 14 copper-to-edge violations; I had written DRC 0 for it by mistake. 108 deg gave 2.) The shelf cross-run passes over P1a: 4 mm above its top (z 320). bus_A still 0.2 mm below the flex at (-135.8, 21).
- DRC at 106 deg: 0 violations, 0 unconnected. Centreline 273.2 mm; neck times (scaled from the recorded times, adiabatic, not measured): see neck_time.py output, T4-T5 about 86 ms.
- The whole flex is now 454 x 110 mm (y -43.5...67.1): bigger panel, price not read.


## Update 3 (2026-12-02): Docan cells with 20 mm welded M6 studs (Chris on MB-5, "Yes grow.")
- The cell module drops 5.5 mm; the spine and flat S move from neutral z 203.05 to 197.55. Everything else stays.
- `tail3.*`, `flex3.kicad_pcb`: same outline except the straight riser, which is 5.5 mm longer. Bend 1 end 28.08 → bend 2 start 142.88 = 114.8 mm (needed 112.2 + slack 2.6). Box 460 × 110.7, area 6106 mm²; DRC 0 / 0.
- M6 nuts (10 AF, corners r 5.77) at cell x, y ±33.5: nearest flex edge 3.7 mm in plan; rings 19.9 mm from the nearest stud (`stud_check.py`). The M3 ring and its tapped hole in the bar are unchanged (main-battery keeps them in tower17).
- Electrically: 5.5 mm more of each 0.85 mm tap lane is about 3 mΩ, so the neck times barely change (estimate).
- Not live: re-plot after main-battery's clean run. The NextPCB cart flex (P-E115379ASA5) is now the wrong length too.

## Update 4 (2026-12-03): T5 ring moved for the 90° pack+ bar step (Chris on MB-17, "Decision: Build it")
- T5 (CELL4, pack+) ring from (110.86, −26) to (110.86, −31.0), on main-battery's request; ring, stiffener, M3 tap and everything else unchanged. Copy `flex3-t5.kicad_pcb`, outline for CAD `flex_outline_t5.json` (pack coords, outline + holes as cad/flex_outline17.json). DRC 0 / 0.
- CELL4 0.5 mm tap lane 2.2 mm shorter (323.6 → 321.4 mm), NTC5 5 mm shorter; neck unchanged, so the T4-T5 neck time gets very slightly shorter (better) and the balancing drop on CELL4 falls by about 1 %. Estimate.
- Ring 18.6 mm from the nearest stud; flex edge ≥ 3.7 mm from every M6 nut in plan.
- ⚠️ The T5 U-loop leg (x ≈ 116-120) still crosses the new bend region (x 113-129, y −25…−20.6) in plan: 17.6 mm² (was 20.2). Whether it lies flat over the bend is for main-battery's 3D run.
- Not live until main-battery's run is clean.
- **Revised same day (main-battery: the step is a solid copper wall at x 113..129, y -25..-20.6, so nothing may cross there):** T5 is now **mirrored**: its U-loop runs on the -x side (down leg x 101.9..105.9) and the NTC, fuse and neck sit on the +x side of the ring. No flex inside the wall zone (0 mm²); in the band y -25..-20.6 the flex reaches x 105.9. Nut clearance still ≥ 3.7 mm everywhere. CELL4 0.5 mm lane 323.6 → 309.2 mm, NTC5 606.7 → 587.3 mm, GND spine lane ends at T5's GND drop. DRC 0 / 0. Generator: `flex_gen_t5.py` (adds `MIR = {'T5': -1}`). ⚠️ The mirrored tab's compliance (tab_fe.py) is assumed equal to the old one by symmetry, not re-run.
