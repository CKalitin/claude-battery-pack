# v17: option D, everything above the cells inside the module footprint

NPB-360-12TB on deck 1, NTS-400P-112 on deck 2, 80 mm fan centred on the rear plate (D54), power strip along −y, BMS board over the inverter (D39). New decisions: [D40–D55](../../docs/v16-decisions.md). Harness lengths: [docs/harnesses.md](../../docs/harnesses.md). BOM: [bom.md](bom.md). Cooling: [cooling.txt](cooling.txt).

![hero](renders/v17b_01_hero.jpg)

![module, exploded](renders/v17b_07_exploded.jpg)

![harness](renders/v17b_04_harness.jpg)

## Result
| | v16.3 | **v17** |
|---|---|---|
| Inside L × W × lid [mm] | 424 × 186.8 × 318 (25.2 L) | **341.2 × 170.8 × 337.7 (19.7 L, −22 %)** |
| Outer L × W × H incl. feet [mm] | 437.9 × 206 × 391.7 | **352.3 × 190 × 422.6** (D56: Docan studs) |
| Above the cells | converters 135 wide, rear void | inside x ±156, y ±79 (exceptions below) |
| SCS parts (estimate) | $1,825 | **$1,826** ⚠️ (floor, charger bracket, deck 1 live 2026-12-01; end plates, deck 2, bay plate, rear plate live 2026-11-30; rest scaled) |
| Heat, UPS case | 77 W | **100 W** (400 W inverter + 20 A charge + 5 W LEDs) |

**Past the footprint (listed by `clearance_v17.py`):** the front zone (LED board, spacers, diffuser, the LED lead and the PE lug), the rear-wall hardware (fan screws, chassis-reference lug, the antenna bulkhead and, outside the rear plate, the Wi-Fi antenna) and the lid-mounted parts. No converter, copper, fan or board is outside.

## Checks (all PASS, 2026-12-01 run, tag `v17-layoutA-clean`; rods–LED 3.00 mm)
| Check | Script / output | Result |
|---|---|---|
| Interference, all pairs | `cad/run_tower17.py` | **0** unexplained; 7 ALLOW entries (wires are checked by signed distance to every part), all used, each justified in the script |
| + to − bare copper | `cad/clearance_v17.py` → [clearance.txt](clearance.txt) | **10.9 mm** (the Ø15.9 SB175 washers; rule ≥ 10) |
| Pack copper to chassis metal | same | **7.3 mm** (relay coil tab 85 to the charger case; rule ≥ 7). Collectors to end-plate standoffs 7.6; shunt to wall 8.9 |
| Pack copper to series bars | same | 12.0 mm |
| Mains to LV wiring and pack copper | same | 6.4 mm (rule used ≥ 6) |
| Under the lid | same | highest internal part: see clearance.txt (under 1 mm) (inside z 337.7) |
| Fuse lift-out prisms (wiring, structure) | same | clear |
| Top-down assembly, tool access | `cad/assembly_v17.py` → [assembly-check.txt](assembly-check.txt) | every step's sweep clear; every driver / socket path clear |
| Service, lid off | same | each MRBF lifts 150 mm after only its own nut, lug and leads; the Z-strap comes out with every other lead in place |
| SCS bend rules | `cad/flats17.py` → [scs_dxf/DFM_report.txt](scs_dxf/DFM_report.txt) | all OK; facet flats 13.67 mm vs 6.59 minimum; lid holes 6.4 mm, slots 6.6 mm from a bend vs 6.0 |

The checks prove geometry only: rigid sweeps, with leads treated as flexible. Wires are splines routed by `cad/wire_router.py` (bend radius and clearance in its log); the assembly sweep uses their straight-segment approximation.

## What changed vs v16.3
| Item | v16.3 | v17 |
|---|---|---|
| Converters | NPB-450 + NTS-400P, 205 × 135 | NPB-360-12TB flat on deck 1; NTS-400P turned end-for-end on deck 2 (z 276.3) |
| Charger stop | CAN / remote | TE V23134-B1052-C642 relay, rear +y corner |
| Cooling | NF-A14 pack fan | 80 × 15 fan (SameSky CFM-8015CF-130-301) centred on the rear plate, 4 × M5 × 10 thread-forming screws for plastic from outside, the maker's own size (S9, McMaster 99461A977; D54, MB-15, review-pebond7) |
| Power bay | C1 module across the front | Strip along −y on one copper plane (z 249.8–253.0) on a G10 bay plate: shunt → SB175 → 2151 → GV141BAX → 5191 + Z-strap |
| Pack straps | long − band to the front | short Zs: − riser at the rear to shunt node A; + riser at the front to the 5191 |
| BMS | front board back | **213.4 × 65 (rev B): the board is the bridge**, on four 45 mm posts over the inverter; the G10 bridge, its posts, standoffs and screws are gone |
| Front board | LEDs + control | LEDs only; 3 mm gap to the diffuser; 309 lit pixels |
| Lid | AC at the rear | C14 + 5-15R over the front corner, button rear −y, SB175 face 2.6 mm above the lid (mating face 88.9 off the bar) |
| Shell | F 15, W 190 | F 15, W 174 (D45, method D); rear plate 9.75 mm behind the footprint (D41) |
| Module | G10 floor + frame, standoffs y ±55 | **v16-lite (D53): flat .125 G10 floor, .250 G10 deck 1 on 20 mm standoffs; the D47 tray and rails are gone (tag `v17-tray-clean`)** |
| Wiring | envelopes + harness.py | all of [harnesses.md](../../docs/harnesses.md) as routed splines with end connectors |

## Deviations from `converter_packing.py` opt_D()
| Item | Packing | As built | Why |
|---|---|---|---|
| Box | ≈ 314 × 168 | 336.9 × 170.8 | rod ends stand 6 mm past each end plate; front LED zone 17 mm; facet and frame geometry |
| SB175 | box 55.6 × 44, "straddling" rails side by side | long axis along x, rails end to end, centre (−32, −47) | 55.6 mm across the strip hits the lid facet or the charger |
| Shunt | x −150…−66.5 | x −149…−65.5 | − riser flange geometry (hole ≥ 8 mm from the bend) |
| 2151 | y −37.75 | y −47 | top contact discs ≥ 7 mm from the inverter case |
| 5191 + in-bar | in-bar under the GV14; fuse y −19…4 | 5191 at (123, −2) along +y, fuse y 21…44; in-bar beside the GV14, which is turned 45° (flange ears and terminals share an axis) | no live bar under the contactor; fuse clear of deck 2 and the bridge |
| Lid inlet / outlet | (138, 20) / (138, 58) | inlet Schurter 6100-3 3-144-633 (146.7, 9), mounted from inside, solder terminals (MB-23); outlet Qualtek 739W-X2/45 (147.5, 50) | off the lid facet, clear of the 5191 lift-out; live parts ≥ 6 mm from pack copper and LV (lid reviews 1–3) |
| Fan | y −10…30, z 276.3 | centre (7.78, 296.78) | on the rear-hole grid so its screws land in grid nodes |
| Deck 2 | two rectangles, no supports | one outline; 4 nylon posts (−150, −17), (−150, 38), (95.9, −26), (115, 74) | screws reachable after the inverter is on |
| BMS posts | – | (−100, −16.5), (105, 7), (±, 40) | J203 and the 5191 fuse lift-out |
| Bay plate | — | 5 nylon 25 mm standoffs on deck 1 | — |

## Assembly order (checked by `cad/assembly_v17.py`)
**Build stand (not pack parts; review-pebond3 M1):** two 2×4 offcuts (38 × 89 × 250 mm ⚠️ nominal) laid across the bench at x ±90, under the shell floor from step 0b until after step 4 (front plate home, trim on) (clear of the hold-down holes at x ±155.7); **4 Keystone 435 round spacers (2 per plate; buy 6)** (#8, L 31.75, OD 5.89, ID 4.52, aluminium), 4 ISO 7089 M4 washers (one between each plate and its spacer: the spacer's land on the Ø5.5 plate hole is only 0.2 mm) and 4 × ISO 7380 M4 × 40 A2 to park each plate 32.55 mm out on the two **bottom** tab screws (y ±77.8, z 40; tip 2.7 mm past the tab). Tether limits (`assembly_v17.py` measures them along the parked route: wall band, over the body-B top tab at the front, to the parked barrel): see the run log, against 83 / 103 / 103 mm usable (cut − 2 × 6 mm crimp strip − 5); never lay a jumpered plate on the bench (300 mm: the check's positive control). **A parked plate is held by two M4 screws (≈ 0.5 kg, 2.7 N shear each) and only the clamped washer faces resist tipping: don't lean on it or knock it; steady it by hand while lowering the module and the diffuser.**

00. **Hand-tap the bus_A sense holes** (bench, before anything else; MB-31): SendCutSend can't tap bus_A (25.0 mm wide, its tapping needs ≥ 1 in), so each of the 3 bus_A pieces arrives with its sense hole only drilled Ø2.6 (the M3 × 0.5 tap drill). Tap it **M3 × 0.5 by hand** (hardware-bom.md T8): bar flat in a vise between soft jaws, tap square to the face, a drop of cutting fluid (or light machine oil) on the tap, half a turn in and a quarter back to break the chip, straight through the 3.175 mm copper. Blow out the chips, clean off the oil with isopropyl (C9), and check with an M3 screw that it runs in by hand. Do it before the bars go near the cells: copper chips in the module are a short. The 2 sense taps on bus_pack_pos / bus_pack_neg come tapped by SCS.
0. **Wall PE bonds on the loose body halves** (review-pebond2 M1: the torque tool reaches these screws only now). On each half, before the shell is joined: ring, **DIN 6796 M3 conical spring washer** (concave side to the ring; the lock: it holds clamp as the ring beds in, review-pebond4 M1), ISO 7380 **M3 × 4** into each wall clinch nut (S-M3-0, head inward, z 304): body B x 132 (`w_pe_bf` wall end) and x −124 (`w_pe_lb`), body A x −120 (`w_pe_la`). **0.4 N·m with a Wiha TorqueVario-S 0.1–0.6 N·m** (36850, handle Ø23 × 127, 195 mm overall) and a 2 mm hex micro-bit, coaxial with the screw; never a plain key (a hand-tight key spins the nut: PEM torque-out 0.9 N·m). Bond screws come from their own labelled bags (S14, S16): an M3 × 6 from the lid bag in a wall pokes into the lid skirt. **Side bumpers (P20, McMaster 95495K24, added 2026-12-15, D52):** wipe the coat with isopropyl (C9), then stick one 12.7 mm square pad, tapered face inward, inside each wall at x ±151.9 mm, z 188 (deck-1 height; 2 per half). They are the module's side stops; fit them now, while the inside of each half is open.
   **Front-plate PE stack on the loose front plate** (bench, plate inner face up): on its FH-M4-12 stud (y 75, z 324) the PE splice ring (**TE 35605**, 12–10 AWG M4, one barrel for the four PE tails of the A1/A3 harness, tongue toward −y), then the `w_pe_bf` front ring (**Panduit P18-8R-C, uninsulated**: its bare barrel is at PE potential) with its **tongue down and 40° toward −y (toward the pack centre; 35–45°: below 35 its barrel meets the body-B top tab, above 45 it nears the splice-ring barrel)** so its barrel clears the body-B top tab when the plate slides on (review-pebond3 M2), then a **DIN 6796 M4 conical spring washer** (McMaster 91477A141, 18-8, OD 9, h 1.3; **concave side to the ring**: it is the lock, keeping clamp as the coat and the tin-plated tongues bed in, review-pebond5 M1), then an **ISO 4035 M4 thin hex nut, zinc-plated steel class 04** (McMaster 90695A035, 7 AF, 2.2 high; steel, so it can't gall on the stainless stud). Hold the F2 tongue at **40° (35–45°)** while the nut runs down, then **1.6 N·m on a Wiha TorqueVario-S 0.8–5.0 N·m** (26463) with the Wiha 27526 1/4″ bit holder, a Wera 870/1 adaptor and a Wera 8790 HMA Deep 7 mm socket. Worst-case thread past the nut 2.38 mm (PEM L − 0.4, h max of washer and nut). If the washer is found flat and loose after service, replace it. No torque tool fits this nut once the plate is on (the body-B wall is 10.4 mm from the stud axis; a click-wrench head is Ø28: assembly_v17 positive control).
0b. **Rear-plate PE stack on the loose rear plate** (bench, inner face up; same Wiha driver, 0.4 N·m): S-M3-0 nuts, head inward, y ±49, z 324. −y: H2b IMD chassis ring first (tongue toward −y; its BMS end stays free until 9b), then the body-A jumper ring (`w_pe_la`), DIN 6796 M3 spring washer, **M3 × 5**; +y: body-B jumper ring (`w_pe_lb`), spring washer, **M3 × 4**. **Join the halves on the stand:** set both halves on the two blocks, floors butted at y 24, then **park each plate 32.55 mm out**: spacer over each bottom tab hole, M4 washer on the spacer, ISO 7380 M4 × 40 through the plate, washer and spacer into the tab tap, 1.0 N·m. The parked plates tie the halves at both ends and stand their stacks clear of steps 1–3 (front stack ≥ 6.7 mm in front of the diffuser path; rear stacks 8 mm behind the module). The top screws can't be used for parking: their tips stand in the diffuser's path at the front and meet the rod nuts at the rear (assembly sweep). Bench bond test now (body halves and both plates): a spun nut is cheap to fix here.
**What holds it (every step, checked by `assembly_v17.py` "supports"):** 0b–1: each half on the blocks + one parking screw per end; from 1: the 4 module hold-downs tie the halves (the blocks stay); parked plates: their spacers and screws; from 1b / 4 each plate is home on its 7 screws; after step 4 lift each end in turn (≈ 12 kg ⚠️ estimated) and slide its block out: the pack stands on its legs.
**Why the rear plate goes on after the module (review-pebond2 M1):** the rear stacks stand 5.2 mm off the plate and the G10 floor passes 2.35 mm from it as the module is lowered; notching the floor was tried and fails the 1.6 mm web rule (0.23 mm to its hold slot; the stacks sit between the hold and key slots).

Then top-down:
0c. **Module clamp and cell terminals** (bench, cells at 30–40 % SOC; maker-rules CELL rows, 2026-12-09): stack the 8 cells and 9 Mylar insulators in the tray between the end plates, anti-seize on the 4 M6 A4 rods, **new** DIN 985 nylocs. **Preload by torque above running torque** (EVE rev E Table 16: 3000–7000 N, max 10000 N): run each nut down until it is about to touch the end plate; on the Wiha TorqueVario-S, start at 0.8 N·m and step up 0.2 N·m until the nut turns without clicking: that setting is the running torque R (≤ 4.0 N·m for a new M6 nyloc; above that, replace the nut). Set **R + 1.0 N·m** and tighten the four nuts in a cross pattern, two passes. With K 0.12–0.20 (anti-seize) that is 0.83–1.39 kN per rod, **3.3–5.6 kN on the stack**. Measure and record the end-plate spacing at the four corners (the service baseline for swelling, docs/structure.md). **Cell terminals:** DIN 127 M6 split washer under each Docan M6 nut, 4 N·m (EVE Table 7 pole maximum 6 N·m); check the stud end is at least flush with the nut top (full thread engagement with the washer in); if not, stop and re-check the bar thickness. Torque stripe on each nut.
1. **Pack module** (bench): serrated-flange bolts (DIN 6921: M8 node A on the −, M10 5191 on the +) up through the strap flanges, Kapton over the heads, before the straps go on (the serrations hold the head: thread torque is ≈ a third of what the head can react; hold the thread end with pliers to start). Lower into the body (straight down between the parked plates), 4 M4 × 20 up into the captive nuts with a 2.5 mm L-key from below (the blocks leave 35.8 mm under the heads; the old "pack on its side" isn't possible with the plates tethered).
1b. **Rear plate** (film strip on its inner face, MB-16; its PE stack done at 0b): take out its two parking screws, washers and spacers, slide it 32.55 mm along +x, flex tail held up out of the way; plate screws from outside. Fold the rear jumper loops up into the rear corners and tape them to the plate (untaped at step 10), and tape the H2b lead upright at y ≈ −57.
2. **Deck 1** (bench: charger, relay, bay standoffs, deck-2 posts screwed from below; charger leads P1a / P2 in the terminal block (MEAN WELL publishes no torque: snug the terminal screws with a hand driver, then pull each lead with ≈ 20 N: no movement); **charger side screws (MEAN WELL publishes no maximum depth): before fitting the charger, run each M3 side screw through its bracket into the case by hand: it must seat its head without bottoming (any stiffness before the head seats: stop, add a 0.5 mm washer)**; relay bracket M4 × 12 + new nyloc at running torque + 1.2 N·m (found as in step 0c); TE publishes no bracket-hole or tab size: before fitting, check the M4 passes the bracket hole and push one 6.3 mm receptacle onto each relay tab and pull it off by hand (firm click and grip; a loose fit means a 4.8 mm tab: stop and swap receptacles); P1a's relay end left free); **charger-top bumpers (P21, McMaster 95495K65, added 2026-12-15):** stick 2 domes on the charger top, 8 mm in from its +y edge, 62 and 130 mm from its −x end (clear of the inverter screw heads); they stand 0.32 mm under deck 2. Before lowering, straighten the flex tail and tape it upright against the rear plate's inner face (it reaches z ≈ 384, the plate top is 391; it stays there until step 11). Lower deck 1 (its flat S lies under deck 1), 4 screws. Then the C13 slides in.
3. **LED board, 4 spacers, diffuser** in front of the module; press `w_pe_bf` flat against the body-B wall first (y 82.5–85.4: the diffuser passes at 81.8); it stays parked there until step 4. M3 from the front with a 2 mm hex L-key in the 32 mm gap to the parked front plate (swept).
4. **Front plate** (with its PE stack, step 0; no light pipe since MB-34 option C: the charge slot is open over the top pixel row): parking screws, washers and spacers out, slide it 32.55 mm along −x, then dress `w_pe_bf` into its modelled route (review-pebond5 M2): from the barrel straight down for 2 mm, then into the 4 mm gap between the outlet's place and the LED board (x ≈ 163.5), under the outlet's footprint (z ≤ 298; the lid and outlet come later) and out to the body-B wall band, its slack as one wide loop down the wall (lowest z ≈ 271) up to the wall nut. **Every bend ≥ 6 mm radius (3 × OD), none at the barrel mouth**, then the rubber edge trim (P22, McMaster 8507K43, 4 pieces × 12 mm) pushed up onto the four legs (it blocks the plate if fitted first).
5. **Power bay** (bench, upside down; Blue Sea publishes no stack order or mounting torque for the 5191 / 2151: stack = block on its M10 mounting bolt (8.47 N·m maximum, Blue Sea's only published torque), then on each M8 terminal stud the fuse, then the bar or ring, then Blue Sea's supplied nut at 7.5 N·m; no Blue Sea cover is fitted (the lid and the bay plate shield them); **SB175**: fit the 180BBS contacts with both D-flats toward +y, then slide the 940 housing on dry before the bay is lowered: if it only goes on turned 180°, turn the housing, not the bar; the Z-strap foot M6 at 8 N·m on a DIN 6796 disc, torque stripe; contactor and SB175 nuts under the plate; **contactor held only by its two M8 studs, flange ears unused (MB-35 deviation, docs/contactor-mounting.md): before fitting, straightedge across both terminal faces, nothing on the header proud of them (C4); M8 nuts 8 N·m with the DIN 6796 disc free in the Ø19 relief, then a torque stripe on each nut (C2)**; hex bolts in hex pockets cut in the bay plate, bearing on the copper (node B M8, 2151 M10, foot M6); 2151 M10 thin nut before the SB175). Lower onto the standoffs, shunt node-A hole over its bolt; 5 screws.
6. **2151 fuses** (30 A, 50 A). 7. **Node-A nut** with the GND ring. 8. **5191 + MRBF 250 A**, M10 nut.
9. **Deck 2 module** (bench: inverter, its four plugs, fan lead, BMS board on its posts, J7; **nylon parts (no maker torque): finger tight + ¼ turn**; before fitting each Essentra CBTS150A post, run an M3 × 8 into each end by hand: it must take ≥ 13 turns (6.5 mm) without bottoming, else use the M3 × 6). Lower, feeding P1a's free FASTON up through the relay opening; 4 nylon M4 from above. Then P1a on relay 30, and the relay coil receptacles on 85 / 86 (they can't go on after the flex tail is down: it has 2.6 mm slack).
9b. **H2b BMS end**: untape the H2b lead from the rear plate; its ring under the **H201 ISO 7380 M3 × 8**, tongue toward −x (the lead arrives along +x; one R 6 turn at the rear-plate ring, PE bend gate 2026-12-04), 0.5 N·m with the same Wiha driver, vertical (H202–H204 nylon went in on the bench).
10. **Fan**: 80 × 80 × 15, held against the rear wall; 4 × M5 × 10 thread-forming fan screws (S9) from OUTSIDE, 0.7 N·m (the charger is 24 mm away inside). Then untape the rear PE jumper loops and press them into their routes behind the module end plate; the +y jumper (`w_pe_lb`) goes **under** the flex tail, which is still taped over it until step 11 (lift the tail's edge tape, press the jumper in, re-tape).
10a. **Antenna pigtail** (MB-34; Linx CSI-RGFB-300-UFFR; Linx gives no bend radius: no bend tighter than R 7.5 mm, the larger of its sibling pigtails' drawings, i.e. lay it round a 15 mm mandrel, never kink at the U.FL or the jack): from inside, push its jack out through the rear Ø8.3 hole at (y −54.47, z 273.44) in **2 Keystone 7687 nylon shoulder washers** (one from each face; no D-flat, no metal washer); nut outside with an 8 mm wrench, 7–10 in-lb (0.8–1.1 N·m). **Ohmmeter: jack body to plate OPEN** (the coax shield is the BMS ground = pack−; the chassis floats under the IMD). **Hold the jack's inner hex with a second 8 mm wrench while torquing, and put Loctite 222 on the nut** (the round hole and nylon washers don't stop rotation). **Bench-fit first:** screw the antenna on before assembly and check it seats fully on the thread left past the nut (≈ 4.2 mm); if it doesn't, replace the inner shoulder washer with a 0.25 mm flat nylon washer (review-c2 A1). Coil the coax on deck 2 until step 14. *Not at the bench (0b): the jack's 18 mm inward tail sits where deck 1, the shunt bar and the deck-1 screw driver pass (assembly check 2026-12-04).*
10b. *(moved to 0 / 0b, review-pebond2 M1: no torque tool reaches the rear bonds once deck 1 and the flex are in.)*
11. Untape the flex tail, lay it down beside the fan and plug it into the BMS (J1). BMS board on its four 45 mm posts (fitted with deck 2): H201 metal with the chassis ring, all four on nylon posts; H202–H204 **nylon M3 × 8, no washer**, H201 ISO 7380 M3 × 8 with the chassis ring (fitted at 9b).
12. **Charger leads:** P1b on relay 87 and its lug on the 2151 charger stud; P2 lug on node B (bottom).
13. **Inverter leads:** P3 lug then the LOAD+ ring on the 2151 inverter stud, nut; P4 lug on node B (top), nut. P1b, P3 and GND lie on the deck-2 shelf: one tie every 50 mm through the hole pairs, heads up.
14. **Signal harness:** J2–J8; J9 box-air NTC (P17, TEWA TT02, lead cut to 200 mm, added 2026-12-15): its tip in free air at about (96, 60, 316), near the inverter's AC end, touching no metal, its lead tied to the harness ⚠️ probe and tie point not yet modelled; shunt pair, relay coil, taps, LED link; antenna coax: untape it from the rear plate, lay it up the rear −y column (one S-loop), over the H2b and button leads and along y 14.5 under the lid, then press the U.FL onto the ESP32 once (rated 30 cycles); bundle ties (the chassis ring went on in 0b / 9b).
15. **Z-strap** (service disconnect) with the B+ ring under its top nut.
15b. **Contactor checks (MB-35, C2/C3):** before the lid goes on, shake the pack by hand and drop the bay end 2–3 cm onto a bench pad; then check both GV14 torque stripes, the copper at T1/T2 for bending and the contactor seating. Retorque the M8 nuts to 8 N·m after the first 175 A bench run and after this check. Any movement: stop and fit the flange screws (option B in docs/contactor-mounting.md).
16. **Bond test** (every PE joint went on at step 0 / 0b on the loose body halves and plates). Bench bond test (docs/enclosure.md: ≥ 10 A for 60 s, ≤ 0.1 Ω, at a lid-screw clinch-nut thread in each body half). **At 24 h, repeat the bond test** (no re-torque: the wall and rear screws can't take a torque tool in the filled pack; coat creep under a ring stack shows up as resistance). A failing joint: lid off, and if it is a wall or rear-plate bond, the pack comes apart to step 0.
17. **Lid:** wire inlet, outlet, PE and button beside the pack (150 mm loops), close. The three PE lid leads fold back into their modelled lanes (docs/harnesses.md §3 "Bend radius, every PE lead"): lid lead in the front corridor (one U at y −17), inlet and outlet leads each one flat U in the free zone y −20…−55; every bend over a ≥ 9 mm mandrel, never at a barrel mouth.
18. **Antenna** (Linx ANT-2.4-LCW-RPS): screw it onto the rear RP-SMA jack by hand, 7–10 in-lb, **holding the jack's outer hex with an 8 mm wrench so the jack can't turn and twist the coax inside** (review-c2 A2), and fold it up (whip top z 325, under the handle, 11.5 mm clear of the fan exhaust circle).

17b. **Inverter heat test (MB-36, Chris 2026-12-09 "Decision: A"):** MEAN WELL asks for ≥ 15 cm clear at both inverter ends; the pack gives ≈ 40 mm (AC end) and ≈ 20 mm (DC end), accepted as a deviation on this test. Lid on, pack fan running, a thermocouple taped to the inverter case top over its DC end. Run a 400 W resistive load from the outlet for 1 h from ≥ 50 % SOC; log case and box-air temperature every 5 min. Pass: no inverter shutdown or fault LED, case temperature levels off. Fail: record the trip time and temperature, and rate the pack's inverter at ≈ 250 W continuous in the user notes and the firmware UI.

## Before you plug anything
- **Lid off, pack isolated (Z-strap out): never plug or unplug live** (Molex note, pcb). GV14 COIL (J4) comes out first; J3/J4 sit 3 mm apart.
- **Joint bolts** (pass 5 M1): three hang from their pockets on tape until the nuts are on. Put a bead of epoxy round each hex head in its pocket on the bench (foot M6, node B M8, 2151 M10) so the Z-strap's foot bolt can't drop when its nut comes off. Let it cure before the plate is flipped. The two flange bolts (node A, 5191): Kapton only, hold the thread end with pliers; they sit over the cell area, so lay a sheet of Mylar under the deck-1 window while working.
- **Buy ISO 4017 bolts, M10 = 16 mm across flats** (DIN 933 M10 is 17 and won't enter the pocket).
- **BMS B+ connectors J203, J204, J206 (Mini-Fit) are never mated or unmated live** (pcb PCB-25 audit, layout-guidelines.md §13): plug them before step 15 puts the B+ ring and Z-strap in; for service, take the Z-strap out and park the B+ ring first, then unplug.
- **USB-C J601 is bench-only** (spec: no case opening): reached with the lid off; its mating face is 0.55 mm behind the BMS edge, so use a plug with a slim overmould (GCT USB4105). **Plug reach checked in the model 2026-12-07** (STLs of 4 Dec, triangle-bbox sweep of the USB-C overmould envelope 12.35 × 6.5 mm, centred on J601 at x 5.0, z 324.55, out along +y from the board edge at y 45.0): nothing in the path for **35.7 mm** (lid skirt at y 80.7; with the lid off, body B wall at y 81.8, its top edge level with the plug centre). So a straight plug whose overmould + strain relief is ≤ 30 mm fits, with the cable bent up over the wall, lid off; a right-angle (up) plug is easiest. Mating depth: GCT plug gap ≥ 1.85 mm vs the 0.55 mm recess, 1.3 mm left (pass-4 m11). Not checked: a real cable's bend radius over the wall edge ⚠️ (bench only).
- **Fuses and live parts:** with the Z-strap out the 5191 stud and the B+ ring stay live: park the ring in a boot or on a dead post; F201 is dead only with the ring off. LOAD+ and F202 can hold the inverter capacitor charge.
- **Torque table:** `docs/torque.md` (first version, nothing measured). ⚠️ SB175 studs, Tesla shunt thread and the Eaton MRBF sheet are unresolved.

## Copper (1/8″ C110) at 175 A continuous / 210 A
| Narrowest section | mm² | A/mm² @ 175 / 210 |
|---|---|---|
| In-bar (18.7 wide; 26 wide at A1) | 59 | 3.0 / 3.6 |
| Z-strap run (15) | 48 | 3.7 / 4.4 |
| − rail (19) | 60 | 2.9 / 3.5 |
| + rail at the 2151 M10 hole (widened to 28; 18.2 net); straight since 2026-11-30, the 12.8 mm corner (5.2) is gone | 58 | 3.0 / 3.6 |
| + rail elsewhere and + riser (20) | 64 | 2.8 / 3.3 |
| − riser (22.5) | 71 | 2.5 / 2.9 |

⚠️ Temperature rise not computed. v16 accepted a 4.9 A/mm² neck; nothing here is above 4.4.

## Cooling (as built)
**Superseded for the fan: see [docs/cooling.md](../../docs/cooling.md), "80 mm fan (D54)".** The table below is the 40 mm fan with the perforated LED board (both gone).
| Rear-plate case, UPS 100 W | Fan flow [CFM] | Box rise, mixed / front-only [K] |
|---|---|---|
| Ø4.8 everywhere | 5.1 | 20.8 / 46.7 |
| **Ø6.1 in front of the fan (as drawn, 0 parts)** | 6.8 | **17.3** / 45.1 |
| Ø6.5 same positions | 7.3 | 16.5 / 44.7 |
| Ø37 cutout + guard (+1 part) | 8.8 | 14.4 / 43.3 |
| Ø37 cutout, rear grid blanked (+1 sheet) | 8.1 | 15.3 / 15.3 |

Single loads: inverting 400 W 10.6 K, charging 8.7 K. Chosen: Ø6.1 (web 1.68 mm); Ø6.5 leaves a 1.28 mm web ⚠️ under SCS's likely minimum, the cutout adds a part for 2.9 K. ⚠️ Fan curve and orifice model unverified: bench test.

## Open items
**Modelled on assumptions; confirm on the parts before ordering:**
- ⚠️ NPB-360: terminal block and C14 positions, bottom mounting-hole pattern (modelled 15 / 8 mm inset).
- ⚠️ NTS-400P: PP45, CN100, CN301, CN500 positions on the end faces.
- ⚠️ TE relay: pin map and bracket geometry. If the real bracket differs, the relay mount changes.
- ⚠️ SB175: which way the D-flat faces is unproven (wrong = polarity reversed): check a real 180BBS before cutting; GV14 stud length (15.7, scaled off the drawing; nut + plate + bar use 14.4); lid inlet, outlet and button parts not picked.
- ⚠️ SCS minimum web for the Ø6.1 fan holes (1.68 mm in .125) and M3 taps in the .125 rear plate: upload check.

**Design:**
- SB175 has **no bracket and no screws through its housing**. Axially the two 180BBS contacts hold it: Anderson SB175 sheet (Farnell 2892209) gives 111 N average mating force against ≥ 667 N contact retention (6×). Sideways the lid hole (1 mm per side) takes the load. The 111 N then goes through the two ¼-20 studs, the bay plate and 5 nylon M4 standoffs ⚠️ standoffs not tested.
- ⚠️ BMS board spans 205 mm on 4 posts: 39 Hz first mode (pcb, hand calc), 4 mm at mid-span for a 10 N press against an 8 mm gap.
- ⚠️ Deck 2: rear posts moved in for the fan; FE 0.61 mm at 5 g, 55 Hz (docs/structure.md), assumed masses.
- Fan: SameSky CFM-8015CF-130-301 (bom.md P4); fan screws S9 M5 × 10 18-8 pan thread-former, McMaster 99461A977 (hardware-bom.md); tape C3 Kapton (Chris has it). ⚠️ CN100 power and fan-lock behaviour unread. Flex: 2.6 mm slack can bow onto the rear plate (MB-16). LED 2×2 plug 1.3 mm from the unfused B+ header (D55). ⚠️ Side bumpers (bom.md P20, P21): parts not chosen.
- **PE through powder coat (2026-12-04, hard rule 15):** every coated part has its own SCS PEM part, pressed before coat and capped: front plate FH-M4-12 stud (the PE lug), rear plate S-M3-0 clinch nuts × 2 (head inward; were F-M4-2 flush nuts until review-pebond M2), body B S-M3-0 clinch nuts × 2, body A S-M3-0 × 1, lid FH-M3-10 stud at (167.5, 60). Rings + DIN 6796 M4 spring washer + ISO 4035 M4 thin nut (front stud), ring + DIN 6796 M3 spring washer + nyloc (lid stud), or ring + DIN 6796 M3 spring washer + button head (clinch nuts) on bare threads: every PE stack has an elastic element that keeps its clamp as coat and tongues bed in (fasteners17 lock check, review-pebond5 M1); three short 18 AWG green/yellow jumpers (B front → front stud; A rear → rear −y; B rear → rear +y) make one bonded path to every panel; the rear plate links the halves. No screw through coat carries earth. Path, SCS rules and bench test: docs/enclosure.md.
- **Service and the PE chain (review-pebond MINOR 6):** the bond runs in series PE → front stud → body B → rear plate → body A. Taking the front-stud nut off disconnects both body halves and the rear plate; taking the rear plate off disconnects body A and the IMD chassis reference. Lid removal keeps every bond. **Service only with mains unplugged and the Z-strap out.** No bond can take a torque tool in the built pack (review-pebond3 MINOR 6): **front plate:** lift the lid, take the 7 plate screws out, slide the plate 40 mm forward on its leads (w_pe_bf and the lid harness hold it), lay it inner face up on a block at stud height, re-torque the stud nut on it (1.6 N·m, Wiha 26463 + 27526 + 870/1 + 7 mm deep socket; the DIN 6796 washer concave to the ring), slide it home and re-dress `w_pe_bf` into its route (bends ≥ 6 mm radius; its wall loop gives the 40 mm); **wall or rear-plate bond:** the pack comes apart to step 0 (module out) — a spun or high-resistance wall bond means a full teardown, accepted in D58. Then repeat the bond test before mains goes back on.
- ⚠️ Tight wires: many CAD runs bend below the 3 × OD rule (per-run numbers: `cad/wire_router.py` log). The LED, A2, LOAD+ and P2 leads are the worst. They are short leads between fixed connectors; add slack on the bench and check the bend by hand.
- ⚠️ End plate yields locally at EVE's 30 kN; .375 plates not adopted (a cascade; the miss is 12 % peak).

## Model and how to run
```
~/.venvs/cad/bin/python cad/run_tower17.py            # build, interference, STL + STEP
~/.venvs/cad/bin/python cad/clearance_v17.py
~/.venvs/cad/bin/python cad/assembly_v17.py
~/.venvs/cad/bin/python cad/flats17.py && ~/.venvs/cad/bin/python cad/bom_v17.py && ~/.venvs/cad/bin/python cad/analysis/budget_D.py
~/.venvs/cad/bin/python cad/analysis/cooling_D.py
xvfb-run -a ~/.venvs/cad/bin/python cad/render_tower17_plain.py all
```
- `cad/tower17.py` shell, module, decks, converters, relay, BMS, lid; `cad/bay17.py` power strip and copper; `cad/harness17.py` wiring and length table.
- STEP: `claude_battery_pack_v17_assembly.step`.

## Renders
- **Studio renders of every view, 16 Dec 2026** (Blender Cycles, the model that passed the 16 Dec checks; 39 views): [v17-blender-renders-2026-12-16.pdf](renders/v17-blender-renders-2026-12-16.pdf), source text [blender-renders-2026-12-16.md](renders/blender-renders-2026-12-16.md); PNGs in `cad/out_tower17/img_blender/v17b_*`, `v17c_*` (regenerate with `cad/render_blender.py`, ≤ 8 views per heavy-run, `--samples 32 --w 1600`, ≈ 2 min a view). Not in the model yet: the two lid WAGO 221-412s and the box-air NTC probe.
![hero](renders/v17p_01_hero.jpg)
![rear](renders/v17p_02_rear.jpg)
![power strip](renders/v17p_04_power_strip.jpg)
![section](renders/v17p_05_section.jpg)
![harness](renders/v17p_06_harness.jpg)
![harness plan](renders/v17p_07_harness_top.jpg)

- Assembly sweeps (audit 2026-12-03): rigid parts are now swept against placed wires and the flex too. Each pass of a rigid part past a flexible one is either fixed or listed in `cad/assembly_v17.py` DEFLECT with how the lead is moved aside (flex tail taped upright against the rear plate, P1a fed through the relay opening).
- Module hold-down: 4 M4 × 20 button screws up from under the shell into DIN 439 thin nuts in the end-plate pockets (threadlocker); drive them with the pack on its side before the decks go in ⚠️ tool access not in the automatic check.
- Series busbars (MB-22, 2026-12-03): bus_A, bus_B and bus_C are one SendCutSend part ordered ×3. Fit **bus_B turned over** (its sense-tap hole then sits at y 5 of 25 instead of 20); A and C go in as cut.

- **Lid mains wiring order (lid review 4, 2026-12-03):** the C14 inlet snaps in from the front, and the A1 cord's molded C13 plug cannot pass the 19.7 × 29.9 cut-out. So the harness vendor ships C15 with the inlet end **stripped and tinned, heat-shrink boots loose**. At lid assembly: (1) snap the inlet (6162.0005) into the lid; (2) slide a boot on each lead, hook it through its solder eyelet (L, N, PE), solder, shrink the boot; (3) strain-relief tie within 30 mm; (4) press the outlet's 14 AWG solid tails into its IDC slots (Qualtek's IDC tool or a flat blade per its sheet ⚠️); (5) bench check before first power: insulation test L/N to PE at 500 V DC ≥ 10 MΩ ⚠️ (megger), PE continuity lid stud → PE lug < 0.1 Ω.

- **Lid mains wiring order, superseded (Chris, MB-23, 3 Dec: "Decision: A"):** the inlet is the **Schurter 6100-3 (3-144-633)**, mounted from INSIDE the lid. C15 + C17 arrive as one vendor-built lid harness (inlet soldered and booted, C13 fitted, hipot and pull tested). At lid assembly: (1) offer the inlet up from inside into the 28.5 × 21 cut-out; (2) 2 × ISO 7380 M3 × 10 button screws from outside, spring washer + nut inside, 0.4 N·m; (3) press the outlet's 14 AWG solid tails into its IDC slots; (4) bench check PE continuity, lid stud → PE lug < 0.1 Ω. The "Lid mains wiring order" above (Chris solders) no longer applies.
