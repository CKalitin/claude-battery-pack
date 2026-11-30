# Sense flex: electrical design, draft 1 (2026-11-30)

**Not locked.** Waits for main-battery's answers (end). Sources: cad/tower17.py (geometry), docs/v14-design-notes.md §1, Hirose FH12 catalog, hw/ (BMS rev B md5 7a54acfe). ✓ = checked by me, ⚠️ = assumption.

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
Pitch 36.954 mm; taps (pack x, y): T1 (−110.9, −26.0), T2 (−73.9, +26.0), T3 (0, −26.0), T4 (+73.9, +26.0), T5 (+110.9, −26.0). Node names from the −x (pack−) end: T1 = CELL0 ... T5 = CELL4 ⚠️ (main-battery to confirm). Spine at y −17. Screw M3 into the 3.175 mm busbar. Trace length to J201 (tail 216 + spine + tab): about 260 mm (T1) to 490 mm (T5).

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
| Tap traces | 0.40 mm, 0.25 gap; GND 0.6; NTC 0.15-0.20; J201 fingers 0.35 ± 0.03 at 0.50 pitch |
| Tap neck | 0.10 × 3 mm at the ring root, coverlay open 0 ⚠️ (keep covered), with tear stop |
| Balancing drop | 66 mA × 0.40 mm × 35 µm: 1.2 Ω/m × 0.49 m = 0.6 Ω → 40 mV, only while balancing (BQ measures with balancing off ⚠️) |
| Ring pad | M3: hole 3.2, land 7, ENIG; FR4 stiffener under it |
| Bends | 8 mm wide at R 4: strain ≈ 0.13/8.13 = 1.6 % in the outer fibre (tail total thickness ≈ 0.13), static bend ⚠️ check against RA copper limit at the fab |

## 5. Proposal to main-battery (simpler flex, less stress)
**Put the spine on the +y side of the taps, or at least at +17 instead of −17.** The tail must reach y 36 anyway, so a −17 spine buys a 50.6 mm jog. At +17 the first jog is about 19 mm (or none if the spine reaches y 36), the tail shortens by about 30 mm, and only one jog remains. Open: what is at y +17...+60 under the tail on the rear end plate and beside the fan (27.8), and which deck parts it meets; tabs to the −26 taps then cross 43 mm of cell top (vents at y ±12).

## 6. Not done
Outline of spine and tabs, trace layout, NTC sites, fab choice (Chris: shop around, not NextPCB by default), DFM, coupon.
