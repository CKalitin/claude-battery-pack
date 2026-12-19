# Structure: how the cells are held, and what carries the pack's weight

Model: `cad/analysis/structure_v16.py` (numbers in [`v16-structure.txt`](v16-structure.txt)); figure: `cad/analysis/structure_fig.py`.

![load path](../versions/v16-c1-power-module/renders/structure_load_path.png)

## 1. Requirements
| # | Requirement | Source |
|---|---|---|
| S1 | Pack (≈ 27 kg) stands on its feet and is carried by the two handle slots without yield or buckling, with margin for a drop | Owner question 2026-11-27; 5 g drop as in v14 review |
| S2 | Cells held at EVE's recommended compression, 3–7 kN; never above 10 kN instantaneous | EVE PBRI-LF105-D06-01 rev E, Table 16 |
| S3 | The clamp survives end-of-life swelling (≤ 30 kN in a rigid fixture) | EVE rev E, Table 17 |

## 2. Load path (top-down)
1. **Cells → end plates.** The 8 cells and 9 Mylar insulators are clamped between the two 6061 .313 module end plates by 4 M6 316 A4-70 rods (D36) at 3.3–5.6 kN (running torque + 1.0 N·m per rod, v17 README step 0c; EVE rev E Table 16 recommends 3000–7000 N, so the earlier 2.94 kN = EVE's 300 kgf fixture preload was just under it, 2026-12-09). The cells stand in the bent cell tray (D47).
2. **Upper parts → end plates.** Tray 1 (charger), tray 2 (inverter) and the power bay sit on the upper M4 standoffs, which stand on the end plates.
3. **End plates → body.** 4 × M4 screws come up through the body floor into captive M4 thin nylocs in the end-plate feet (x ±151.9, y ±46).
4. **Body → front/rear plates.** The two L-shaped 5052 .063 body halves form a U section (walls 287 mm tall). They carry the load as a beam to the wall tabs, with 7 × M4 per end into the plates.
5. **Plates → ground or hands.** The 6061 .125 front/rear plates carry the feet (standing) and the handle slots (carrying).

## 2a. What constrains the module in v17 (D47, the cassette)
Full write-up, options and simulations: [module-mounting.md](module-mounting.md). 22.2 kg module + decks.
| Direction | Cells | Module in the shell |
|---|---|---|
| Down | tray floor, flat on the shell floor | end plates stand on the same tray |
| Up | two top rails, 0.5 mm over the cell shoulders (yield 10 g, module-mounting §5) | 4 × M4 into captive nylocs |
| Sideways | tray webs (bottom) + rail webs (top), 0.4 mm per side | −y feet in their slots (0.15 mm); +y feet float |
| Lengthways | end plates + 4 M6 rods | front feet in the shell floor (0.15 mm); the rear floats 2.85 mm for swelling (rod ends to rear plate, `clearance_v17.py`); the − riser then pulls ≤ 306–431 N per pole (EVE limit 700 N, plastic hand bound, `docs/neg_strap_growth.txt`) |

**How the two body halves are joined.** There is no fastener on the seam itself. The halves butt at y +24 (0.5 mm gap), under the cell tray, which covers the seam. They are tied together by three parts:
- the front and rear plates (each half's wall tabs, plus half A's floor tab, all M4);
- the two module end plates (one M4 per half at each end, through the floor and tray into the end-plate nylocs);
- the lid (3 × M3 clinch nuts per wall).
For vertical loads each L half is its own beam, so the seam carries no shear. (The U-section numbers above count both halves together; each carries about half.) Why two halves: a one-piece U fails SendCutSend's U-channel rule, base 149 mm vs 2 × wall 597 mm (DFM_report.txt).

## 3. Results (1 g / 5 g drop)
| Check | Load | Capacity | Margin |
|---|---|---|---|
| Body bending, wall top (compression when standing) | 0.12 / 0.62 MPa | wall plate buckling (k 23.9, 287 × 1.6 mm) 48 MPa | 386× / 77× |
| Wall shear | 0.14 / 0.70 MPa | shear buckling 10.8 MPa | 77× / 15× |
| Floor flat in compression (pack carried upside down) | 0.08 / 0.41 MPa | 30 MPa | 367× / 73× |
| Module hold-down M4 (floor pull-through, Ø7 head) | 272 N each at 5 g | 4.8 kN | 17.7× |
| Plate → wall tabs, 7 × M4 bearing | 78 N each at 5 g | 2.5 kN | 32× |
| Upper standoffs (Euler, fixed-free) | 57 N at 5 g | 104 kN | 1,800× |

**Nothing external buckles.** The shell is lightly loaded because the stiff module carries its own weight to the end plates, and the 287 mm walls make the body a deep beam. The tie rods are **tension** members: the cells push the end plates apart. Only the cells and their insulators are in compression, face to face over 130 × 196 mm, so there is nothing slender to buckle.

## 4. Cell compression and swelling (EVE rev E)
| Clamp force | Rod stress (4 × M5, A_s 14.2 mm²) | vs A2-70 proof 450 MPa | End-plate deflection (v13 FE, linear) |
|---|---|---|---|
| 2.94 kN preload | 52 MPa | 8.7× | 0.08 mm |
| 7 kN (top of EVE's range) | 123 MPa | 3.7× | 0.19 mm |
| 10 kN (EVE instantaneous max) | 176 MPa | 2.6× | 0.27 mm |
| **30 kN (EVE EOL swelling, rigid fixture)** | **528 MPa** | **0.85× — rods yield** | 0.80 mm |
| 30 kN with **M6 A4-70** (A_s 20.1 mm², v16.3) | 373 MPa | 1.21× | 0.80 mm |

- Frame stiffness: rods 33.9 kN/mm in series with the two plates 18.9 kN/mm = 12.1 kN/mm. The rods reach proof at 25.6 kN, after **1.9 mm** of stack growth past preload (0.64 % of the cell stack).
- **This is a real gap.** v13 sized the module for an assumed 10 kN. EVE's own document now gives ≤ 30 kN at 80 % SOH in a rigid fixture. In a compliant frame like ours the force will be lower, but how much lower depends on the cell's swelling stiffness, which EVE doesn't give.
- **Done (D36, owner approved 2026-11-27): M6 316 A4-70 rods.** Proof 36.2 kN ≥ 30 kN (1.21×); the rods reach proof after 2.46 mm of stack growth. Losing options kept below.
- **Options considered:**
  - **(a)** M6 A4-80 rods (A_s 20.1 mm², proof 600 MPa → 48 kN, ≈ +$5).
  - **(b)** Keep M5, log the stack length at each service and re-shim. Rods that yield only stretch: they relax the clamp, they don't break.
  - **(c)** Add disc springs under the rod nuts to cap the force (one more part per rod).
  - I lean to (a): same hole pattern, 1 mm larger holes in SCS-cut plates, nothing else changes. ⚠️ Not done.

## 5. Sources
- EVE LF105 spec PBRI-LF105-D06-01 rev E, 2023-05-31: Table 2 (3C 30 s), Table 13 (pulse MAP), Table 16 (compression 3–7 kN, max 10 kN), Table 17 (swelling BOL ≤ 3 kN, EOL ≤ 30 kN), §3.3 (fixture: 300 kgf preload, PET film). Copy read 2026-11-27 at static.ticimax.cloud ✓ (EVE document, third-party host).
- 5052-H32: E 70.3 GPa, yield 193 MPa, UTS 228 MPa ✓ (standard values). Plate buckling coefficients k = 23.9 (bending), 4.0 (compression), 5.35 (shear), simply supported ✓.
- Masses: the v16 roll-up (CAD volume × density, catalog weights) ⚠️ ±0.3 kg.

## 6. Open items
- ✓ EOL swelling vs rods: M6 (D36).
- ⚠️ End plate at 30 kN: FE done 2026-11-30 (99.5 percentile 399 MPa > 276). 30 kN is EVE's rigid-fixture figure; ours is compliant. Log the stack length at service. 7075 (500 MPa) only comes to .250 at SCS, under EVE's 8 mm splint rule.
- ⚠️ The handle-slot edge in .125 plate: comfort only, not strength.

## Side loads (pack laid on ±y), 1 g: checked by FE 2026-11-30
| Model (front end of shell floor + tray, CalculiX, `cad/analysis/mount/fe_side.py`, `fe_side2.py`) | Lean at z 300 | Peak stress (5052-H32 yield 193 MPa) |
|---|---|---|
| Hand estimate (41 mm free cantilever, no tray) | 3.4 mm | 105 MPa |
| FE, shell end face fully held by the front plate (optimistic) | 0.08 mm | 14 (99.5 %), 29 max |
| **FE, shell held only at its 3 lower plate screws (pessimistic)** | **0.44 mm** | 30 (99.5 %), **67 max** → yields at ≈ 2.9 g |
- The hand model was ≈ 8 × too pessimistic at best: it ignored the tray and put the bolts in mid-floor; they are 13 mm from the plates.
- Reverted: deck 1 at ±81.9 as a stop (Chris OK'd it), rod pins, front screws through the plate: **not needed**. They stay as options in git history.
- ⚠️ Not modelled: bolt slop, tray/floor contact (bonded here), end-plate bending, deck posts' own sway, the lid, drops. Mesh 6 mm (one tet through the 1.6 mm sheet): stress ± 30 %, est. Static 1 g only.
- Cell orientation: EVE's LF105 rev D has no rule against lying on a side (docs/cells.md, 2026-11-30).

## Module-to-case: open question (Chris, 2026-12-01, "how do you know the module itself will be constrained?")
- Held only at the floor: 4 M4 (x ±151.9, y ±46), feet in slots; 6.4 mm air per side (walls inside ±85.4, end plates ±79); nothing above the floor. FE covers 1 g on a side, not drops, slop, the rear end or the wall's own stiffness.
- **Proposal, not decided:** deck 1 as a side stop near the top. Hand estimate [calc, clamped plate 341 × 287 × 1.6 mm, centre load]: the wall panel is about 57 N/mm, so a stop in the middle of the wall would push it out by millimetres; bear **near the four corners** (x ±140…156), where the wall is held by the end plates and tabs, not along the whole edge. Needs an FE of wall + tab at those corners and a side-drop case before it's claimed. Losing options so far: rod pins, front screws through the plate (git history), whole-edge contact (wall too soft, est.).
- Breaks the ±79 footprint rule for deck 1 only (widening OK'd by Chris 2026-11-30).
- Seam: butt at y +24, 0.5 mm; the tray covers it inside except 4 mm (rear) and 14 mm (front). A lap needs a 1.6 mm step, below SCS's minimum joggle (≈ 8 mm in our notes).

### Side-stop FE (D52), 2026-12-01, `cad/analysis/mount/fe_wall_stop.py`, logs in docs/fe/
1,000 N outward on a bumper, front half of one body half, held at its three plate screws, linear, 6 mm mesh (one tet through the sheet, ± 30 % est.), cropped edge at x 40 free in y, z (moves more than the pad: pessimistic), no lid, no plate flex, bumper itself rigid.
| Bumper at | Wall movement | Stiffness | Stress 99.5 % per kN (yield 193) |
|---|---|---|---|
| deck corner (x 147, z 220) | 7.64 mm | 131 N/mm | 536 MPa |
| **end plate (x 152, z 188)** | **3.24 mm** | **309 N/mm** | 355 MPa |
| end plate (152, 196) | 3.29 | 304 | 355 |
| end plate (152, 170) | 4.49 | 223 | 418 |
| end plate (152, 60) | 3.81 | 262 | 401 |

Reading [calc]: the floor alone yields at ≈ 2.9 g on its side (fe_side2). Two end-plate bumpers (617 N/mm) share about half after the gap closes: floor yield ≈ 6.0 g with no gap, ≈ 4.1 g with a 0.5 mm gap; each pad ≈ 41 N per g, wall 99.5 % stress ≈ 15 MPa per g, but the 99.9 % value (≈ 33 MPa/g) is near yield at ≈ 6 g. **This is an improvement, not a drop case**: the 0.10 m drop pulse in module-mounting.md is ≈ 37 g. Rubber is in series with these numbers and lowers them. Not modelled: drops, screw slop, rear end, lid.

## Deck 2 with its rear posts moved (D54, 2026-12-01, FE)
`cad/analysis/mount/fe_deck2_posts.py`: .125 G10, four posts pinned, inverter 1.1 kg ⚠️, BMS 0.35 kg ⚠️ (masses not re-read). New posts (−132, −6), (−143, 28): 1 g sag 0.12 mm, 5 g 0.61 mm, 12 MPa, first mode 55 Hz. Old post positions on the same (cut) deck: 0.15 / 0.77 mm, 14 MPa, 49 Hz. Screws, post bending and deck-1 flexibility are not modelled.

**Re-run with the MB-48 posts (independent review, 19 Dec):** a post moved from (95.9, −26) to (−37, −28) and the deck-2 tab is deleted. 1 g sag 0.12 → **0.21 mm**, 5 g sag 0.61 → **1.05 mm**, first mode 55 → **36 Hz**.

## Copper tolerance stack (overnight audit 2026-12-03, copper M3) ⚠️ open
- The Z-strap and the Tesla shunt each join a cell-referenced flange (pack± bars, hung off cells 7–8 / 1–2) to the deck-referenced bay plate. Estimated vertical stack ≈ ±1.4 mm RSS, ±3–4 mm worst case (4 copper bends at SCS ±0.015 in, copper and G10 thickness, cell height ⚠️, standoffs); horizontal ±0.8–0.9 mm against 0.2–0.33 mm hole float.
- The Z bars are stiff (≈ 8 kN/mm at the 5191 hole, estimate): tightening the strap nuts closes any gap by loading the MRBF, the 5191 and the cell terminals.
- Done (2026-12-03): series bars A/B/C have one round hole and three 6.6 × 9.6 slots along x.
- Plan, to settle before the copper order: seat the strap joggle and the shunt node B 1.0 mm low and close the gap at assembly with tinned-copper shim washers; slot the strap foot hole along y; add a measure-and-shim step to the README. Alternative: a catalog laminated flexible link.
