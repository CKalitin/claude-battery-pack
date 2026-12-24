Verdict: RELEASABLE for the bare-metal gaps (0 BLOCKER, 0 MAJOR, 4 MINOR open). Scope: the gap classes of `worst-gaps-brief.md` on the STLs of 24 Dec 2026, 23:24 to 23:26 UTC. Not a verdict on the whole order: `clearance.txt` of the same run says OVERALL: FAIL for another reason (finding 1).

# Independent worst-case gaps, v17 option D, 24 Dec 2026

Every air gap that has a floor is above it, as built with the G10 key in place. The two smallest margins: cell stud c2− to a charger foot screw, **3.35 mm against 3**, and across the main fuse, **2.5 mm against 2**. One pair, the pack − antenna jack to the lid, is insulated by nylon and has only 0.72 mm between the metals (finding 2).

Axes: +x front, +y converter side, z up. All values in mm.

## Results

| Class | Pair | Nominal | Worst case | Floor | Result | Position (x, y, z), first part to second |
|---|---|---|---|---|---|---|
| 1. Pack + to pack − | SB175 washer + to washer − | 10.90 | **9.33** | 7 | PASS | (−26.5, −47, 246.6) to (−37.5, −47, 246.6) |
| 1 | + rail to SB175 washer − | 11.40 | 10.36 | 7 | PASS | y −47, z 246.6 to 249.8 |
| 1 | + rail to − rail | 11.90 | 10.5 (project; mine 11.00) | 7 | PASS | from (−26.5, −57, 253) |
| 1 | + rail to inverter − lug, bare tongue | 12.30 | about 11 ⚠️; 12.11 at the worst lug angle, no other play | 7 | PASS | node C (−45.5, −66.5) |
| 2. Pack copper to chassis | F201, F202 clips to lid | 6.10 | **about 4.2** ⚠️, held by the board's headers; plain sum 1.72 (see below) | 3 | PASS | (102.2, 14, 331.6) to z 337.7 |
| 2 | Stud c2− to charger foot screw | 8.10 | 3.35 | 3 | PASS | charger foot, −y side |
| 2 | Shunt bar to −y wall | 8.90 | 3.8 (project; mine 6.0) | 3 | PASS | wall at y −85.4 |
| 2 | Pack + bar to front deck standoff | 7.64 | 3.9 (project; mine 4.34) | 3 | PASS | (140.5, −46, 197.2) |
| 2 | Pack − bar to rear end plate | 8.38 | 3.98 | 3 | PASS | rear end plate |
| 2 | Stud c5− to charger foot screw | 7.72 | 4.22 | 3 | PASS | charger foot, −y side |
| 2 | bus_A, bus_C to end plates | 7.29 | 5.39 | 3 | PASS | bar ends |
| 2 | F201 solder tail (cut to 0.7) to inverter | 7.30 | 5.70 | 3 | PASS | under the BMS board |
| 2 | Cell stud to charger case, G10 deck between | 7.60 | 6.78 | 3 | PASS | under the charger |
| 2 | C02's B+ ring, bare barrel, to inverter | 17.05 | 11.95 as drawn; **4.11 at its worst angle** | 3 | PASS | worst angle: (106.1, 33.3, 285.5) to (100, 33.3, 285.5) |
| 2 | Lid earth rings, bare tongues, to F202 clip | 11.43 | about 9.5 at any angle | 3 | PASS | stud (123, 39) |
| 2 | Antenna jack (pack −) to lid | 0.82 flange, 0.72 shoulder | 0.72, less any float | 3 | insulated, not an air gap: finding 2 | (56, −47), lid |
| 3. Across the main fuse | 5191 foot to foot disc | 6.53 | **2.73** with the key, 2.42 without | 2 | PASS | (133, −9, 255.5) |
| 3 | 5191 foot to in-bar | 7.00 | **2.5** (project; mine 2.94) | 2 | PASS | (133, y, 253) to (140, y, 253) |
| 3 | M10 head to in-bar | 6.10 | 2.7 (project; mine 3.22) | 2 | PASS | (133.9, −2, 249.8) to (140, −2, 249.8) |
| 3 | 5191 foot to strap foot | 7.00 | 3.06 | 2 | PASS | (133, −14, 253) to (140, −14, 253) |
| 3 | Pack + bar to in-bar | 8.00 | 3.7 (project; mine 4.10) | 2 | PASS | (132, y, 253) to (140, y, 253) |
| 3 | Pack + bar to strap foot | 8.00 | 3.8 (project; mine 4.69) | 2 | PASS | same edge, z 253 |
| 3 | Strap still off: 5191 foot to in-bar | 7.00 | 2.88 with the key, **0.55 without** | 2 | PASS only with the key | build steps 8 to 15 |
| 3 | C02's B+ ring to the fuse's lower contact | 18.48 | about 17.5 at any angle | 2 | PASS | (125.5, 24.3, 283.5) to z 265 |
| 4. Across each 2151 fuse | 50 A and 30 A: upper to lower contact | 14.30 | 13.80 | none given | reported | the fuse's own height |
| 4 | 50 A output to 30 A output | 6.20 | 4.70 | none given | reported | (55.2 to 61.4, −47, 280.3) |
| 4 | Stud end to + rail, inside the block's foot | 1.00 | 0.5 (project) | none given | NOT CHECKED: Blue Sea's plastic, seen on arrival | studs at x 45.2 and 71.4 |
| 5. Mains | Bare inlet joints to strap-top nut (low voltage) | 18.08 | 13.58 | 6 (AGENTS.md) | PASS | (140.7, 18.8, 302.7) |
| 5 | Charger lead's jacket to Z-strap | 6.40 | about 4.9 ⚠️ | 6, which the project checks at nominal | PASS at nominal; insulated jacket | (144.5, 44, 289.1) to (144.5, 41, 283.5) |
| 5 | Bare outlet L or N lug to earth lug | 10.36 | 8.36 ⚠️ | none given | reported | (142.8, 53, 321.5) |
| 5 | Bare inlet joints to their flange screw | 12.99 | 11.99 | none given | reported | inlet |
| 5 | Bare outlet lug to lid; to lid earth nut | 16.84; 22.26 | 15.34; about 20 | none given | reported | (142.2, 53, 321.5) |
| Extra | Contactor A1 disc to A2 disc | 8.71 | 7.52 | none | reported | contactor |
| Extra | Series bar B to pack + bar; to pack −; A to C | 11.60 each | 5.90; 7.40; 6.90 | none | reported | cell tops |

"Project" means `cad/worst_gaps17.py` in the full run. Where it is lower than mine by more than 0.2 mm, the table uses its number.

**F201 and F202 to the lid.** Adding every tolerance from the floor up gives 1.72 mm, under the floor; root sum of squares gives 4.50. The plain sum can't happen: the board's plastic headers J3 and J5 stand 5.1 mm higher than the clips on the same board, 12 mm away, so the lid meets them first. That leaves about 4.2 mm after 0.9 mm ⚠️ (my estimate) for header, clip and board tilt.

## The G10 key

It limits the movement, but not to 3.5° as the README and the build plan say.

- With the key, my search found allowed positions with the block turned up to 7.9°.
- **Strap off** (steps 8 to 15): it is needed. The gap is 2.88 mm with it and 0.55 mm without.
- **Strap on:** it adds about 0.3 mm (2.73 against 2.42).
- It works mainly by standing between the two sides: 3.175 mm of G10. It doesn't stop the bar from sliding forward; the bay plate's edge at x 135 does that, 1.1 mm in front of the M10 head.
- Until the fuse goes in at step 15 nothing holds the key down in its slot.

## Entries that said only "over 2"

The earlier audit has three such entries, not two:

| Pair | Nominal | Worst, mine | Worst, project |
|---|---|---|---|
| 5191's M10 nut to strap | 7.75 | **4.70** | 4.31 |
| 5191's M10 nut to foot disc | not listed | **5.34** | not in its printed list |
| 5191's bolt head to foot bolt head | not listed | **5.73** (5.65 without key and strap) | not in its printed list |

## Findings

1. **Outside this scope, close before release:** the full run's summary says NOT CLEAN: one interference (`nut_strap_top` / `ring_pos_bplus`, 2.6 mm³, both on the same net, so not a gap), and `versions/v17-option-d/clearance.txt` (23:33 UTC) says OVERALL: FAIL. The main fuse's lift-out space is crossed by the outlet earth lead `w_a3_pe_out` (131 mm³) and the charger earth lead `w_a1_pe` (1 mm³). Both go to the lid. Fix: move them, or write the exemption with its reason if they always leave with the lid. I did not judge which.
2. **MINOR, antenna jack to lid.** The jack is at pack −, the lid is chassis. Between them are only nylon shoulder washers: 0.82 mm at the flange, 0.72 mm at the shoulder. In a coated lid (1.70 to 1.97) the two 0.81 shoulders can leave up to 0.35 mm of the hole's edge uncovered. As an air gap it would fail the 3 mm floor. Fix: write it down as an insulated joint and measure jack to lid with a meter after fitting. No check covers it.
3. **MINOR, outlet earth ring's sleeve to the F202 clip** (inverter output, live). 3.62 mm as drawn, 2.26 at 5° off, 0.45 at 15°, touching at 20°. The sleeve is insulated and the bare tongue stays over 9 mm away, so no floor is broken. The build plan's ±5° has to be kept. No check covers it.
4. **MINOR, headers to lid.** Seven BMS headers have 1.0 mm under the lid at nominal. The height tolerances add up to 4.4 mm (1.6 as root sum of squares), so the lid may rest on them. Fix: measure header top to lid before closing; the lid's screw holes allow about 0.9 mm upward.
5. **MINOR, documents:** "stops the block at about 3.5°" in README step 8 and `docs/build-plan/11-assembly.md` line 317 is too low. Say that it keeps the foot off the in-bar. The "at least 5 mm" check after tightening is right; keep it.

**What the project's check doesn't see:** the BMS fuse clips, the antenna jack, the lid's earth rings, the bare mains joints, any mains pair (its floors cover only the other classes), and the state with the strap off (it runs only with the strap on).

## Tolerances and play used

| Item | Value | Source |
|---|---|---|
| Copper cut edge | ±0.13 | SendCutSend copper page, read 24 Dec 2026 |
| G10 cut edge | ±0.23 | SendCutSend G10 page, same day |
| Bend position | ±0.38 per bend | SendCutSend bending guide |
| G10 thickness | ±0.30 on 3.175, ±0.56 on 6.35 | from memory ⚠️; SendCutSend publishes none |
| Pack bars on the cell studs | ±2.97 along x, yaw ±1.47° | slot 6.6 x 11.6 on M6 |
| Series bars | ±0.47 at the round hole, ±1.97 at the slots | 6.6 and 6.6 x 9.6 on M6 |
| M10 in the + bar; in the 5191 | 0.45; 0.29 radial | holes 10.5 and 10.3 |
| Foot hex in its pocket; M6 in in-bar; in strap | 0.59; 0.47; 0.37 radial | 10.5 pocket; holes 6.6 and 6.4 |
| Strap on the 5191 stud | 0.50 radial | hole 8.6 |
| SB175 washers | 0.47 play and 0.20 radius each | 9/32 in hole on a 1/4 in stud |
| Cell pole position | ±1.0 in x, ±0.35 in y | assumed ⚠️ |
| Charger and inverter position or height | up to ±1.0 | assumed ⚠️ |
| Least bolt diameters | M10 9.73, M6 5.79, M8 and 5/16 in 7.73 | thread tables, from memory ⚠️ |

Class 3 worst cases come from a search over all these plays at once, with parts not allowed to overlap. The other classes are plain sums along the shortest line.

Left out on purpose: parts of the same net; joints that touch by design; contacts inside a bought part (charger inlet, fuse blocks, contactor). Lugs count as bare only up to their insulated sleeve. Nets come from the design files.

## Controls

| Control | Expected | Measured |
|---|---|---|
| By hand: SB175 washers, 26.8 − 2 × 7.95 | 10.90 | 10.90 |
| By hand: M10 head to in-bar, 140 − 133.9 | 6.10 | 6.10 |
| + washer moved 1 mm toward the − washer | 9.90 | 9.90 |
| In-bar moved 1 mm toward the M10 head | 5.10 | 5.10 |
| Strap moved 1 mm toward the 5191 foot | 6.00 | 6.00 |
| Strap pushed into the 5191 foot | 0 | 0 |

## Compared with the project's check

My numbers were written down first (scratch file, 23:44:56 UTC), then I opened `clearance.txt` and `worst_gaps17.py`. The class 3 search was run longer after that, with the same model; it moved the foot-to-disc result from 3.17 to 2.73 and foot-to-in-bar from 3.27 to 2.94. I was partly unblinded before: README step 8, an allowed source, gives "7.0 nominal, 2.5 worst case".

**Nominal:** the printed pairs agree within 0.2 mm where both of us measure the same metal. The project counts lugs with their insulated sleeves, I count bare metal:

| Pair | Project, nominal and worst | Mine, bare, nominal |
|---|---|---|
| Inverter − lug to −y wall | 8.87, 3.39 | 12.29 |
| Inverter + lug to inverter case | 8.88, 3.28 | 16.23 |
| + rail to inverter − lug | 10.77, 7.21 | 12.30 |

**Worst case, differences over 0.2 mm.** The causes come from reading its code, not from re-running it with my values:

| Pair | Project | Mine | Why |
|---|---|---|---|
| 5191 foot to in-bar | 2.51 | 2.94 | it adds 0.5 of cell stud position, so the + bar turns further, and takes edge tolerance off afterwards; my search also stops slightly short of the true minimum |
| M10 head to in-bar | 2.67 | 3.22 | same |
| Pack + bar to in-bar; to strap | 3.67; 3.77 | 4.10; 4.69 | same |
| M10 nut to strap | 4.31 | 4.70 | same |
| 5191 foot to foot disc | 2.95 | 2.73 | my key may stand askew in its slot, so the block turns further |
| SB175 washers | 10.30 | 9.33 | I count each washer's own play on its stud and its oversize |
| + rail to − rail | 10.51 | 11.00 | it lets both rails turn about their bolts |
| + rail to washer − | 10.65 | 10.36 | washer play |
| Shunt to −y wall | 3.80 | 6.01 | it links stud position, bar turn and shell shift; my sum left out the shell shift and the turn |
| Pack + bar to deck standoff | 3.93 | 4.34 | stud position, which I left out |
| Pack − bar to end plate | 4.47 | 3.98 | I took 1.0 for the pole position, it takes 0.5 |

## Not verified

- **G10 thickness tolerance:** ask SendCutSend, or measure the key and deck 1 on arrival.
- **Cell pole position on the lid:** measure the eight cells.
- **Inside the 5191 and 2151:** I inferred the metal. Look under the 2151's studs on arrival, as the build plan says.
- **A key that leans in its slot:** not in the search. By hand it can lean about 15°; the "without key" numbers bound the case with the strap on, not with the strap off.
- **B+ ring's barrel length and diameter:** the model's values are marked ⚠️ until TE's drawing is read.
- **Outlet lug positions:** scaled from Qualtek's drawing, not dimensioned there.
- **BMS header and clip heights:** no tolerance found; measure on the board.
- **Movement under vibration, and cell swelling:** not included.

## What was done about it (main-battery, 24 Dec 2026)

1. **Lift-out space:** both leads run from a part on the lid to the lid's earth stud, so they leave with the lid before any fuse is touched. Written as an exemption with this reason in `cad/clearance_v17.py`; the lift-out itself is swept with the lid off in `cad/assembly_v17.py`.
2. **Antenna jack:** treated as an insulated joint. The build plan has two ohmmeter checks, jack to lid and antenna to lid, both must read open.
3. **Outlet earth ring:** the ±5° stays in the build plan, with the card and a check that no two sleeves touch.
4. **Headers to lid:** the build plan measures the height above the wall top before closing.
5. **3.5°:** corrected in the README and the build plan.

B+ ring: TE's drawing C-34114 rev D3 and catalogue 65505 p. 13 are read. Barrel end 15.70 max, barrel 3.58 max, barrel start 11.10 min from the hole centre. The model (16.8, 4.0) is on the safe side.
