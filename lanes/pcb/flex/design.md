# Sense flex: electrical design, draft 1 (2026-11-30)

**Interfaces locked with main-battery (section 5).** Sources: cad/tower17.py (geometry), docs/v14-design-notes.md §1, Hirose FH12 catalog, hw/ (BMS rev B md5 7a54acfe). ✓ = checked by me, ⚠️ = assumption.

## 1. What it must do
| # | Requirement | From |
|---|---|---|
| R1 | 5 taps (CELL0...CELL4), 5 NTCs, GND, to J201 (FH12, 0.5 mm, contacts down) | bms intent, J201 netlist ✓ |
| R2 | ≤ 0.10 A per tap continuous: balancing 50 mA typ, 66 mA max, AFE µA | s04 notes ✓ |
| R3 | A short between two taps on the flex or at J201 must open a neck | v14-design-notes §1 |
| R4 | M3 screw per tap, S-loop tab, no solder or spot weld | v14-design-notes §1 ✓ |
| R5 | Two bends, R ≥ 4; jogs cut in the outline; no via, pad or pour in a bend | main-battery 2026-11-30 |
| R6 | One piece, no harness, plugs in by hand (Chris, 2026-11-30) | owner-requirements |

## 2. Geometry read from CAD ✓ (tower17.py)
Pitch 36.954 mm; taps (pack x, y): T1 (−110.9, −26.0), T2 (−73.9, +26.0), T3 (0, −26.0), T4 (+73.9, +26.0), T5 (+110.9, −26.0). Node names from the −x (pack−) end: T1 = CELL0 ... T5 = CELL4 ✓. Spine at y +17 (section 5). Screw M3 into the 3.175 mm busbar. Trace length to J201: 266 mm (T1) to 488 mm (T5).

## 3. Findings
1. **The neck claim in v14 does not hold at the far end as drawn.** A short at J201 sees only the trace resistance: two taps, 0.30 mm × 18 µm, 300-600 mm each, is 1.9-3.8 Ω, so 0.9-1.7 A from one cell ✓ calc. IPC-2221 external gives 0.3 mm × 18 µm about 1.36 A at 60 K rise and 1.70 A at 100 K: **the trace would carry the short hot for a long time, not open in milliseconds.** A plain neck of 0.10 mm × 18 µm (0.77 A at 100 K) opens on 1.7 A but only just on 0.9 A (T5, the longest).
2. **Fix options, in order:** (a) 35 µm copper, tap traces 0.40 mm (loop 0.75-1.5 Ω → 2.2-4.4 A) with a 0.10 mm × 3 mm neck at the ring end, 1.24 A at 100 K, adiabatic melt about 0.2 s at 2.2 A ⚠️ Onderdonk, polyimide heat loss not included; (b) a 0603 chip fuse per tap on the spine (5 parts, defined curve; PCBA on the flex is already wanted by Chris); (c) accept the rating and protect the connector instead. **My default: (a), tested on a coupon before the flex is ordered; (b) if the coupon does not open.** A short at the rings sees only milliohms: the neck opens in ms either way.
3. **Contact: FH12 is rated 0.5 A** and sees the short current until a neck opens.
4. **A single-sided flex cannot route planar with today's pin order** because T1, T3, T5 leave the spine on one side, T2, T4 on the other, and J201 runs CELL4...CELL0 from +y: **double-sided, all vias in the stiffened spine, none in the tail**; tail copper on the cell-top UP face only (it is the face that ends down at J201).
5. **Ring contact can stay on the UP face.** The M3 screw head clamps the exposed ring and the screw carries ≤ 0.1 A into the busbar thread. No copper is needed on the down face for the taps, so the double-sided layer is for crossings only. ⚠️ contact resistance through the screw, loosening over temperature: bench.
6. **NTCs as 0603 parts on the flex** (Murata NCU18XH103F6SRB, the part already on the BMS) over a stiffener at the cell top or bar: no leads or crimps. ⚠️ thermal path and which surface: main-battery.

## 4. Stack, widths
| Item | Draft |
|---|---|
| Base | 25 µm PI; **35 µm RA copper** on the UP face, 18 µm on the other (spine only, removed in tail and bends) |
| Coverlay | 25 µm PI + 25 µm adhesive, both faces; open at rings, NTC pads, J201 fingers |
| Tail total | about 0.13 mm in the bends (single copper); 0.30 ± 0.05 at J201 with PI stiffener ≥ 0.188 |
| Tap traces | 0.50 mm (section 5a), 0.20-0.25 gap; GND 0.6; NTC 0.15-0.20; J201 fingers 0.35 ± 0.03 at 0.50 pitch |
| Tap neck | 0.10 × 3 mm at the ring root, coverlay open 0 ⚠️ (keep covered), with tear stop |
| Balancing drop | 66 mA × 0.50 mm × 35 µm: 0.98 Ω/m × 0.49 m = 0.48 Ω → 32 mV, only while balancing (BQ measures with balancing off ⚠️) |
| Ring pad | M3: hole 3.2, land 7, ENIG; FR4 stiffener under it |
| Bends | 8 mm wide at R 4: strain ≈ 0.13/8.13 = 1.6 % in the outer fibre (tail total thickness ≈ 0.13), static bend ⚠️ check against RA copper limit at the fab |

## 5. Locked with main-battery (2026-11-30)
| Item | Value |
|---|---|
| **Spine** | y **+17 ± 4** (was −17), x −135...+120, ≤ 0.3 thick, 8 mm air to deck 1; stay at \|y\| ≥ 13 of the vents (outline not confirmed ⚠️) and inside the bars (\|y\| 21); **not taped, or one point at T3 only** (a held spine gives T2 2.14 mm = 2.7 % strain, main-battery calc)|
| **Tail** | from (−135, 17): one jog, 19 mm over z 228...270 (24.3°), then the top jog 36 -> 24.5. Centreline **198.8 mm** to the tip (217.4 before). Straight after bend 1: 11.3 mm. The jog corner ends at z 272.2, 4.6 mm under the fan (276.8) |
| **Taps** (M3, Ø2.5 tap, ring on top of the copper, z 208.59) | T1 CELL0 pack− (−110.86, −26); T2 CELL1 (−73.91, +26); T3 CELL2 (0, −26); T4 CELL3 (73.91, +26); T5 CELL4 pack+ (110.86, −26) ✓ matches J201 pins 5...1 |
| Tabs | T1, T3, T5: 43 mm, crossing y 0 at cell boundaries, clear of the vents; T2, T4: 9 mm. Move ± 2 mm x, ± 1 y, ± 0.5 z: S-loop |
| Ring | bore 3.4, OD ≤ 8, FR4 stiffener; **M3 × 5** (0.2 mm FR4 stiffener; pass 10), **ISO 7380 M3 × 5 A2 button head, bare** (dk 5.7, flat face on the ring pad; no washer; main-battery D10, cb71727), **0.6 N·m max**, dry, **no threadlocker** (the thread is the only sense-current path), retorque at 24 h. **No serrated head, tooth washer or Nord-Lock on the flex**: the teeth cut the 35 µm pad (layout-guidelines.md §15) |
| Current | 0.1 A per tap; GND return only AFE current (real ground on J203) |
| NTC | 0603 10 k beside each ring, on the tab |
| Piece | one piece (spine + tail, about 255 + 199 mm flat); split only if a fab limit forces it, and tell main-battery first |
| Neck | within 10 mm of the ring, ≥ 3 mm from other tap copper, coverlay over it, nothing bare within 5 mm |
| Look | no instruction from Chris; amber coverlay |

## 5a. Neck, recomputed with the real lengths
Copper lengths to J201: T1 266, T2 269, T3 377, T4 417, T5 488 mm. Neck 0.10 × 3 mm × 35 µm, adiabatic melt (Onderdonk) ⚠️, one-cell short (3.3 V) at J201, two traces and two necks:

| Tap trace width | T1-T2 | T2-T3 | T3-T4 | T4-T5 |
|---|---|---|---|---|
| 0.40 mm (accepted default) | 47 ms | 67 | 98 | **126** (misses the 100 ms target) |
| **0.50 mm (my choice now)** | 31 | 44 | 64 | **83** |
| 0.60 | 22 | 31 | 46 | 59 |

0.50 mm meets main-battery's 100 ms target on paper for every adjacent pair; polyimide heat loss makes the real time longer. **Coupon test before any order; a chip fuse per tap is the open fallback (main-battery said none by default).** The neck carries 1.24 A for 100 K rise, so 1 A continuous does not open it.
Tail budget at 8 mm: 5 × 0.50 + 7 × 0.25 + 11 gaps × 0.20 + 2 × 0.50 edges = 7.45 mm ✓.

## 5b. Layout, draft 1 (flex.kicad_pcb, generated by flex_gen.py, DRC 0 errors, 0 warnings, 0 open; mask bridging allowed at J1 only) ✓
- One piece, 446.5 × 87 mm (pack x −326.5 unrolled to +120, y −43.5...+43.5), about 53 cm² of flex. F.Cu = cell-top UP face.
- Twelve lanes in the tail and spine, 7.45 of 8 mm, nothing but straight lanes and concentric arcs; **no via in the tail or bends**; B.Cu exists only in spine crossings and tabs. 27 vias, 0.45 / 0.2, in the spine and beside the NTCs, all over stiffener patches.
- Tabs are U loops, 4 mm wide, 7 mm between legs (S-loop compliance), T2/T4 reach y 43.5 over the series bar, T1/T3/T5 reach y −43.5. **They cross y 0 at 7 mm from the cell boundary (x + 7), not on it:** 9.5 mm from the cell centre less the 2 mm half width leaves 1.5 mm to the Mylar vent window (6 mm half width) ⚠️ main-battery to accept or ask me to move it.
- Ring: plated 3.4 hole, 7 mm pad both faces, FR4 stiffener; NTC 0603 on F.Cu beside it. Neck 0.10 × 3.0 mm on B.Cu, ends 1.3 mm outside the ring stiffener edge so the edge does not bend it.
- **Real neck times with the real tab copper (adiabatic, one cell, short at J201):** T1-T2 40 ms, T2-T3 54, T3-T4 77, T4-T5 **97** (target < 100 ms, no margin for heat loss; fab trace tolerance ± 20 % on 0.10 mm). 0.60 mm taps would give margin but do not fit the 8 mm strip.
- Length is inside the FPC limits below. NTC return shares the GND lane; GND6 ties to GND at x −128.

## 5c. Fabs (shop around, Chris) ⚠️ calculator prices 2026-11-30, nothing uploaded, nothing in a cart
Common spec asked: 446.5 × 87 mm bounding rectangle, 5 pieces, 2 layers, 25 µm PI, 1 oz, ENIG 1 µ", yellow coverlay both sides, stiffeners, bare (no NTC assembly), ship to Canada by DHL.

| | NextPCB | PCBWay | JLCPCB (2026-12-01, not signed in) |
|---|---|---|---|
| Boards [USD] | **186.13** (166.13 with first-order promo) | 244.24 (241.80 with 1 % member discount) | **75.88** (73.88 in their desktop app) |
| Shipping [USD] | 25.45 (15.45 promo) | 40.28 | 25.51 (UPS DDP) |
| **Total [USD]** | **211.58 list / 181.58 promo** | **282.08** | **101.39** |
| Build | 6 days | 6-7 days | 4-5 days |
| Options actually set | 4/4 mil, 0.2 drill, 0.2 mm film, **adhesiveless RA**, PI 0.1 mm + FR4 0.1 mm stiffener (its defaults) | ≥ 0.06 mm track, 0.15/0.35 hole (form defaults), copper type not offered, stiffener "both sides" with **no material or thickness chosen** | |
| Not like for like | FR4 stiffener thickness to set | RA copper has to be asked for; stiffener thickness unset, so its price may rise | |
| 0.10 mm neck on a 446 mm part | 4/4 mil is a menu choice; tolerance not read ⚠️ | form note: "normally min track/spacing is 0.12 mm/0.12 mm (dimension ≤ 150 × 150)", so **0.10 mm at 446 mm must be asked** ⚠️ | 4/4 mil on 1 oz; 0.10 may print 0.08-0.12 |
| Max size | form accepted 446.5; limit not read ⚠️ | form accepted 446.5 | 234 × 490 (250 × 600 with rails, ask) |

- **JLCPCB, options set:** 446.5 × 87, 5 pieces, 2 layers, 25 µm base, 0.2 mm, yellow, ENIG 1 µ", **1 oz electro-deposited**, coverlay 25 + 25, PI 0.20 and FR4 0.2 mm stiffeners, laser cut, "Other" EDA (stiffeners reviewed by hand). Breakdown 8.00 engineering + 19.80 finish + 21.68 stiffeners + 26.40 board. Gold fingers on/off did not change the price; its thickness field was left blank. **Rolled-annealed copper is greyed out whenever 1 oz is selected**, only white print is offered (yellow coverlay: weak contrast), and the quoted price "may change for special cases". JLC regular trace tolerance ± 20 % (0.10 mm neck).
- **ED instead of RA copper (JLC):** my bend estimate is 0.46 % copper strain at R 4, one static bend. ED is more brittle than RA ⚠️; whether it is acceptable is a fab or coupon question, not settled here.
- All three totals are calculator prices, subject to file review. JLCPCB is ≈ 110 USD under NextPCB at list, but with ED copper; NextPCB is the cheapest that offers RA at 1 oz. The promo may go to the BMS or LED order instead, so compare at list.
- Earlier text here said the price is mostly the rectangle: **not tested, withdrawn.**
- Not priced: NTC assembly (5 × 0603) and the coupon; AllFlex and others not read.

## 5d. Checked against the CAD and completed (2026-12-01, flex.kicad_pcb md5 2b694cc6)
- **Outline:** board outline vs cad/flex_outline17.json (f39ccd7): symmetric difference 0.157 mm², worst point 0.0006 mm. Interference, bends and tail in 3D: main-battery's check, not mine.
- **Stack (proposed, not confirmed by any fab):** 25 µm PI base, 35 µm RA copper UP face, 35 µm copper DOWN face kept only in the spine and tabs (etched off in the tail), coverlay 25 + 25 both faces, FR4 stiffeners at the rings and NTCs, PI stiffener at J201.
- **Bend strain (single-copper tail, 160 µm, neutral axis computed, typical moduli assumed ⚠️):** R 4 mm: copper 0.46 %, outer film 2.2 %; R 10 mm: 0.18 %. Section 4's 1.6 % was the outer fibre, not the copper. One static bend.
- **Current and resistance per net** (from the real copper, 20 °C):

| Net | Current | R [Ω] | IPC-2221 10 K limit at its narrowest (internal formula) |
|---|---|---|---|
| CELL0 / 1 / 2 / 3 / 4 | ≤ 66 mA balancing, ≤ 0.1 A by requirement | 0.31 / 0.31 / 0.42 / 0.46 / 0.53 | 0.23 A at the 0.10 mm neck (3 mm long), 0.72 A at 0.50 mm |
| NTC1-5 | ≈ 65 µA (1.8 V over 18 k + 10 k, value not re-read ⚠️) | 0.76-1.30 | 0.37 A at 0.20 mm |
| GND | NTC returns only, ≈ 0.3 mA: ≈ 0.5 mV along 1.79 Ω total (all GND pieces summed) | 1.79 total | 0.44 A at 0.25 mm |

- **J201 end:** tip width 6.5 mm, 12 pads 0.35 × 3.6 at 0.50 pitch, CELL4 at +y (27.25) to GND at 21.75, ears and a pull tab as before. Insertion depth still not stated by Hirose ⚠️, so no depth line is printed.
- **Print colour: black** (white on amber coverlay is hard to read; seen in the render).
- **Labels (new):** each tab says its tap and cell ("T1 CELL0 PACK-" ... "T5 CELL4 PACK+"), the tail says PIN 1 CELL4 / J201 END, THIS SIDE FACES THE BOARD / PIN 12 GND.
- **Not checked:** 3D fit, bend assembly, FH12 insertion by hand (needs parts), coupon, any fab's 35 µm / 0.10 mm / 446 mm limits, peel of the 0.10 neck over the stiffener edge.

## 6. Open
Spine and tab outline, trace layout and NTC pads; crossing via sites (spine, stiffened); fab shop-around (Chris: several fabs, cheapest that meets the spec) and its limits (length, 35 µm RA, 0.10 mm neck); coupon; FH12 insertion depth, front face, lever clearance. **Parts order for one real fit check:** 2 × FH12-12S-0.5SH(55), one 0.5 mm 12-way FFC or flex sample, 10 × M3 × 6 (stainless and plated, serrated).

## 7. Derisked: chip fuses instead of necks (Chris, 2026-12-01: "I'm fine with flex, just so long as it's not high risk")
Supersedes every neck statement above (R3 method, 4 neck row, 5 neck row, 5a times). Record of the rejected rigid board, wires and BMS-fuse options: `../taps/design.md`.
- **Fuse:** F1-F5 (board refs) Vishay MFU0603FF00500P500 (doc 28747 ✓): 0.5 A, 32 V DC, 50 A breaking at 32 V, > 1 h at 1.25×, < 5 s at 2× (1.0 A), < 1 ms at 10×. 361 mV at 0.5 A. On F.Cu beside each ring, over the FR4 stiffener, which now runs to 9.2 mm from the screw; ring-to-fuse copper about 2 mm, 0.8 mm wide. Outline and J1 unchanged; DRC 0, open 0, gate OK.
- **One-cell short at J201** (copper read from the board, hot fuses): 3.2 V: 1.28-1.50 A (2.6-3.0×), inside the < 5 s guarantee. 2.5 V: 1.00-1.17 A (2.0-2.3×); T4-T5 is at the edge. Below about 2.5 V the fuse may not open; the current is then ≤ 1.0 A. 0.50 mm × 35 µm: 0.72 A at 10 K (IPC-2221 internal formula), about 20 K at 1 A ⚠️ estimate. J201 contacts are 0.5 A rated ⚠️ not covered.
- Narrowest copper is now 0.20 mm: no 0.10 mm neck, no ± 20 % question, so any fab.
- Bends: main-battery says up to R 7 fits against R 4 (est.); estimated copper strain 0.27 % against 0.46 %. Its tail outline change, asked.
- ⚠️ Added PCBA on the flex (5 fuses beside 5 NTCs); U-loop of T2/T4 loses 3-4 mm of free leg to the longer stiffener: main-battery to re-check compliance (2.49 mm at T1 is the largest movement). fab/ not regenerated until that closes. Coupon: neck steps obsolete, bend steps still apply.
- **Bend rule, published (JLCPCB pages, search summaries only, pages not opened ⚠️):** single-sided static 6-10× thickness, double-sided 6-12×, multilayer up to 24×. Tail 0.16 mm, single copper: R 4 = 25×, R 7 = 44×; the 10× single-sided figure is 1.6 mm. Other fabs' rules not found; IPC-2223 not read.
- **T2/T4 tabs fixed (main-battery's compliance check):** legs 2.0 mm (were 4.0), stiffener end 8.0 mm from the screw, fuse 5.6 mm. 3D frame FE `tab_fe.py` (E 4 GPa, t 0.20, linear): strain 0.90 % at 0.72 mm (was 1.87 %; main-battery's beam 1.8 %), force 0.4 N (was 3.4). y 0.2 mm 0.53 %, z 0.5 mm 0.05 %. The same model puts in-plane buckling at 0.46 of 0.72 mm in one direction, so the strip leaves its plane early; post-buckling strain is not modelled. The 0.72 mm does not depend on leg stiffness (mean of the five tap movements is 1.43 mm by either stiffness set). T1/T3/T5 legs unchanged, 0.43 % at 1.06. md5 24a023ec, gates pass.
- **R 7 at both bends:** main-battery: no outline change, form over a 14 mm rod on the existing tail, 2.6 mm slack.
- **Fuse height** 0.45 +0.1/-0.05 mm ✓ (sheet): top about z 210.6 by main-battery's stack.
- **Full-pack fault through one fuse (F1 and F5 are both fitted):** typical cold 0.55 ohm, no minimum on the sheet (values are "typical"): 14.6 V / 0.55 = 26.5 A at the fuse itself, less behind copper. 50 A would need under 0.29 ohm (47 % below typical). ⚠️ not a guaranteed minimum.
- **J201 contacts under a slow short (≤ 1.0 A, cells below about 2.5 V): not tested,** rated 0.5 A. A lower-rated fuse does not exist in MFU (0.5 A is the smallest).

## 8. Neck connected by default (Chris, 2026-12-01, PCB-9): adopted in flex.kicad_pcb md5 bfb4f6e4 (main-battery passed the tabs: 0.90 % at 9.2 mm, M3 x 5 fits)
- Neck 0.10 mm wide, 3.2 mm between its 0.3 mm ends, F.Cu over the stiffener, net-tie footprint NK1-NK5, at the outer tab edge (1.6 mm off centre; 1.45 on T2/T4) with no B.Cu under it. Chip-fuse pads F1-F5 left empty as the fallback: cut the neck, check open, solder. Both fitted: the neck (about 15 mohm) carries about 97 %, then the chip.
- Rule: no flex goes on the pack until necks of the same batch have been opened on the bench (4 spares x 5).
- T2/T4 stiffener back to 9.2 mm: 0.93 %. DRC 0, open 0.
- Pass 10 fatigue: the reviewer estimates about 1,200 cycles if the whole movement were reversible (x5 either way). Which share of the movement is reversible (cell breathing) against one-time (end-of-life swelling, assembly) is **not known to me and untested**; nothing here claims a cycle life.
- CUT printed beside the empty pads. Not done: cutting trial, residue of an opened neck, stiffener cooling, 0.10 mm fab price.
- **JLCPCB bare flex, this version (2026-12-01, signed in, files uploaded, nothing in a cart):** 5 pieces 446.54 x 85.99, 2 layers, 0.2 mm, 1 oz ED, coverlay 25/25 yellow, ENIG 1U", PI 0.20 + FR4 0.2: 8.00 + 19.80 + 21.63 + 26.10 = **75.53 USD** + 25.51 shipping, 4-5 days + 3-5 business days. Flex PCBA needs one side 79/119/240 mm with rails: panel editor hung, no assembly price. 0.10 mm neck not confirmed by any fab.
- **NextPCB, this version, bare and fitted (2026-12-01, signed in, files uploaded, nothing in a cart):** calculator prices, 5 pieces, file parsed 446.5 x 86. Set and read back: 2 layers, 3/3 mil, 0.2 mm drill, 0.2 mm film, coverlay both sides yellow, black print, ENIG 1u", adhesiveless RA, PI 25 um, 1 oz, laser, FR4 0.2 + PI 0.2 stiffeners, IPC 2, data conflict "ask". CAD at 1.40.

| [USD, 5 flexes] | Bare | + 5 thermistors each | + thermistors + 5 fuses each |
|---|---|---|---|
| Boards | 185.29 (165.29 first-order promo) | 185.29 | 185.29 |
| Parts | - | 3.10 (25 + 25 overage, 0.06208 each, in stock) | 22.28 (fuses 25 + 15 overage, 0.47948 each) |
| Assembly | - | 317.82 = setup 50.00 + material 20.00 + assembly 6.05 + operation 2.73 + **fixture 239.04** | 326.58 = 50.00 + 20.00 + 12.09 + 5.45 + **239.04** |
| **Subtotal, no shipping** | **185.29** | **506.21** | **534.15** |
| DHL to Canada, 2-5 business days | 25.45 (15.45 promo) | not read (needs the cart) | not read |
| Production | 6 days | 13-15 working days | 14-27 working days |
| Parts lead | - | in stock | fuses 7-18 days |

  - **Fuses add 27.94 USD for 25 fitted:** 19.18 parts (40 bought) + 6.04 placing + 2.72 operation = 1.12 USD, **1.56 CAD each**; production range goes from 13-15 to 14-27 working days. Thermistors add 320.92 USD (449 CAD).
  - **Size:** the form accepts 446.5 x 86 and prices assembly, no refusal and no panel-width rule seen. Their page: without rails a custom fixture may be needed and costs extra. Trials through Step 2, parts and fuses loaded: 5 mm top/bottom rails 193.72 boards, fixture still 239.04; a made-up 200 x 86 with rails 149.99 boards, fixture still 239.04. So in this calculator neither changed the fixture charge. Cause of the charge not stated on the page. "Panel by NextPCB" refuses 1 x 1; "Single piece" is greyed out for our file (form chose Panel by Customer 1 x 1).
  - **Neck:** the form parsed 3.937/5.906 mil (0.100/0.150 mm). 4/4 mil (0.102) is wider than that, so 3/3 is the class that covers it. 4/4 and 3/3 gave the same price. Tolerance on 0.10 mm: not read ⚠️, not confirmed by their engineers.
  - ⚠️ **The bare-board page silently reset** trace class to 6/6 and both stiffeners to "Not Required" when switching from assembly; I set them again. The price shown stayed 185.29 before and after, with 4/4 or 3/3 and with or without stiffeners; review may change it.
  - Not read: shipping for assembled boards, whether flex assembly is accepted at review, how parts over stiffeners are held.
- **PCBWay, this version's size, bare and fitted (2026-12-01, signed in, flexible.aspx calculator, nothing uploaded, nothing saved, no item numbers):** 5 single pieces 446.5 x 86, 2 layers, polyimide, 0.2 mm, track >= 0.06 mm and hole/pad >= 0.15/0.35 (only choices), yellow coverlay, black print, ENIG 1U", 1 oz, bottom stiffeners PI 0.2 + FR4 0.2, E-test 100 %. Turnkey assembly, top side, no China substitutes, SMD count per board. All read back before the assembly prices.

| [USD, 5 flexes] | Bare | + 5 thermistors each | + thermistors + 5 fuses each |
|---|---|---|---|
| Boards | 244.24 | 244.24 | 244.24 |
| Assembly labour | - | 189.17 | 192.46 |
| Member 1 % / order discount | -2.44 / - | -4.33 / -30.00 | -4.37 / -30.00 |
| DHL Canada, 2-4 business days | 40.28 | 40.28 | 40.28 |
| **Total shown (parts not included)** | **282.08** | **439.36** | **442.61** |
| Parts cost, parts lead | - | not shown | not shown |
| Build | 6-7 days (3-4: 303.07, 2-3: 347.97 boards) | assembly time not shown | not shown |

  - Every price: "Final price is subject to our review". Assembly price excludes components; duties and VAT excluded. Origin of the -30.00 order discount not stated.
  - Fuses add 3.29 labour (3.25 in the total), plus parts not shown.
  - ⚠️ **Stiffeners probably not priced:** 244.24 was unchanged after clicking "without" (that click was not read back). Both stiffeners were set on the bottom; the PI side at J201 was assumed, not checked.
  - ⚠️ **Neck:** PCBWay's table gives 0.12 mm minimum track/space at 1 oz (up to 150 x 150 mm); larger sizes are evaluated from the files, and they say a few traces beyond it can still be made. Our necks are 0.10 mm on a 446 mm part. Not confirmed by their engineers.
  - Not in the form: rolled/adhesiveless copper, 25 um PI base, 25 um coverlay, neck tolerance, stiffener areas. They need the notes or files.
  - The form dropped the part counts once when set by script (185.62 for blank counts); typed in, they read back.
- **NextPCB cart, bare flex (2026-12-01 15:06 their time; no checkout, no payment, no message):** item **NX-board3**, 5 pcs, **185.29 USD list, 165.29 with the first-order promo**, before shipping (DHL to Canada 25.45, 15.45 promo, 2-5 business days), build 6 days. Status "Waiting for Payment": the form went straight past review, so nobody has looked at the 0.10 mm neck ⚠️.
  - Saved parameters read back from the cart: 446.5 x 86 (panel 1 x 1), 2 layers, 3/3 mil, 0.2 mm drill, ENIG 1u", PI 25 um, adhesiveless RA, 0.2 mm, coverlay both sides yellow, black print, 1 oz, FR4 stiffener 0.2 + PI stiffener 0.2 mm (shown as "Required(Auto-confirms after 7 days)"), laser, IPC 2, cross-outs accepted, working Gerber "Require Approval (manual only)". "Data conflicts: ask" was set in the form; the detail page doesn't list it.
  - Not in the form, no special-request text entered: stiffener areas (User.1 rings, User.2 PI), which side, neck 0.08-0.12 mm and not to be widened, coverlay over the necks, 25 um coverlay thickness, bend lines. README.md is not in the zip.
  - **Special request added to NX-board3 (2026-12-01 15:20, "Edit Order", price unchanged, still "Waiting for Payment") and read back:** stiffeners all on the bottom (B.Cu) side, FR4 0.2 on User.1, PI 0.2 on User.2, User.3 = bend lines; NK1-NK5 0.08-0.12 mm, not widened or compensated; coverlay over the necks; coverlay 25 um, PI 25 um, 35 um RA adhesiveless; J201 end 0.30 +/-0.05 mm, contacts on F.Cu; no parts; ask before changes. Parameters unchanged after the edit. ⚠️ The stiffener side is inferred: the B.Cu mask Gerber has no openings, pads and contacts are on F.Cu. This replaces the line above.
- **JLCPCB cart, bare flex (2026-12-01, no checkout, no payment): flex-gerbers-cart_Y8, item Y8-9405566A, 5 pcs, 75.53 USD, 4-5 days** (2-3 days +16.60, 24 h +33.10, 12 h +66.20), bare-item shipping estimate 25.51 UPS; whole-cart shipping in bms/hw/fab-notes.md. Read back: Flex, 25 um, 2 layers, 446.54 x 85.99, 0.2 mm, coverlay yellow PI 25 / AD 25, white silk, electro-deposited 1 oz, ENIG 1 u", PI 0.20 + FR4 0.2 stiffeners, no lift tabs, laser, outline +-0.1 mm. "Rolled Annealed" is offered on the form (not priced, not chosen). Stiffener needs manual review ("Other" EDA). **No remark entered: stiffener areas and side, neck 0.08-0.12 mm not to be widened and coverlay over the necks are not on the item** ⚠️. Confirm Production file: No.

## Thinner cells than drawn (2026-12-24, main-battery's question; MB-52)
The flex (in production) is drawn for 36.7 mm cells + 0.254 mm insulators, pitch 36.954. EVE rev E: 36.35 ± 0.50 mm (page read by main-battery). `tab_fe.py`, linear, spine centred on T3, ring clearance not counted; ⚠️ calculated, not measured:

| Cell [mm] | T2/T4 offset, strain | T1/T5 offset, strain | Spine shift if the stack's front is fixed |
|---|---|---|---|
| 36.35 | 0.70 mm, 0.90 % | 1.05 mm, 0.43 % | 1.40 mm |
| 35.85 | 1.70 mm, 2.20 % | 2.55 mm, 1.03 % | 3.40 mm |

- Accepted before for 2.85 mm of growth: 0.72 mm (0.90 %) and 1.06 mm (0.43 %). Growth goes the other way, so it relieves a thin stack.
- **Limit: fit as is if the 8 bare cells total ≥ 290.7 mm.** Below that, move the busbars' M3 tap holes to the flex pattern (x ±110.86, ±73.91, 0 about T3); no flex change, no added part.
- The tail has 2.6 mm slack; T3 to J201 must stay within it, so the end that is fixed matters (main-battery).
- Superseded the same day by "Move the taps halfway" below: a full move to the flex pattern leaves no room for swelling.

### First real cells (2026-12-24, Chris's caliper photos, unclamped, film on, table in docs/cells.md)
Sum 291.4 mm, so it passes the 290.7 total by 0.7 mm. **The total alone is not enough: the taps sit 2 and 3 cells from T3, so the order of the cells matters** (`stack_check.py`; two tap models agree within 0.1 mm):

| Order, rear to front or reversed | Largest T2/T4 offset | Largest T1/T5 offset | Extra shrink per cell before 0.72 / 1.06 mm |
|---|---|---|---|
| C00 to C07 as numbered | 0.70 mm | 1.05 mm | none left |
| The two thinnest (C00, C02) at the two ends, best order | 0.50 mm | 0.75 mm | about 0.10 mm |
| Worst order | 0.80 mm | 1.15 mm | over by about 0.04 mm |

- The end cells don't count towards any tap offset, so the thinnest belong there. No added part.
- Pairing the cells by resistance (docs/cells.md step 4) comes first; this only chooses between orders that pass it.
- 0.72 / 1.06 mm is what was accepted before, not a break point. Tail: T3 moves 0.75 to 1.45 mm with one end fixed, inside the 2.6 mm slack.
- **No more measurements are coming** (Chris on MB-52, 23 Dec: "stay with the slots ... You have all the information you need"). So the design below covers 0 to 0.2 mm of loss per cell (caliper zero error, film and clamping together, ⚠️ assumed range).

### Move the taps halfway (2026-12-24, `tap_move.py`, calculated, not measured)
**Optional.** Chris, 24 Dec: "it's like half a millimeter, right? It doesn't matter". Done only if the busbar files are exported again anyway; nothing waits for it.

**Recommended to main-battery: busbar M3 taps at ±110.34 and ±73.56 mm about T3** (were ±109.81 and ±73.21; the flex holes are at ±110.86 and ±73.91). No flex change, no added part.

Why not the full move: thin cells pull the taps in, and swelling pushes them out by up to 0.71 mm (T2/T4) and 1.07 mm (T1/T5) at the 2.85 mm rod stop. The full move spends all of that room.

Worst error, best cell order, bars following the mean of their cells. Each pair is T2/T4 then T1/T5, in mm; limits 0.72 and 1.06; over the limit in bold:

| Loss per cell | Taps as now: new, swollen | Halfway: new, swollen | Full move: new, swollen |
|---|---|---|---|
| 0 | 0.49 / 0.74, 0.23 / 0.33 | 0.14 / 0.22, 0.58 / 0.85 | 0.21 / 0.31, **0.93 / 1.38** |
| 0.1 mm | 0.69 / 1.04, 0.02 / 0.02 | 0.34 / 0.52, 0.37 / 0.55 | 0.01 / 0.01, **0.72 / 1.07** |
| 0.2 mm | **0.89 / 1.34**, 0.18 / 0.28 | 0.54 / 0.82, 0.17 / 0.25 | 0.19 / 0.29, 0.53 / 0.78 |

- **Halfway uses at most 80 % of the limit** in the best order. In number order it reaches 104 % (loss 0.2 mm), so the cell order still matters.
- **Pack bars:** their far ends bolt to the shunt and the fuse block, not to the cells. If those hold them exactly at their CAD position, T1/T5 reach 1.18 mm new and 1.19 mm swollen (limit 1.06) at 0.2 mm loss with the taps halfway, and 1.70 mm with the taps as now. The holes' play (about 0.2 to 0.3 mm at each joint) isn't counted. If the build order allows, fit the flex screws before tightening the bars' far-end bolts.
- 0.72 / 1.06 mm is what was accepted on 1 Dec (0.90 % and 0.43 % strain), not a break point.
