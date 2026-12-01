# BMS board rev B: fab and assembly notes (PCBWay / NextPCB turnkey PCBA)

Board `bms.kicad_pcb` md5 **066c80a9109cc66e0483746f0493488e** (2026-12-01: on-board fuses F201/F202, review passes 8 and 9; supersedes 38a41502 and every file at PCBWay/NextPCB). Fab files regenerated from this md5 (main-battery GO, 2026-12-01).

Earlier: Board `bms.kicad_pcb` md5 38a4150200f851b8edc59ca34a09aced (2026-12-01: 52 ground vias added to fill empty pockets and double-tie small ground islands, `gen/islands.py`, Chris; nothing else changed from 7a54acfe62cb41c3bfd69da63af60370). **PCBWay: new item W703793AS1P7 + T-1P8W703793A holds the 38a41502 files (2026-12-01, under review); the old W703793AS1P5 is still in the cart with the 7a54acfe files: do not order it. NextPCB still holds the old files.** Fab files (2026-12-01, `gen/fab.py`, which works on a copy). **Quotes only: no order without Chris.** Reviews: docs/reviews/chris-review-pass3, 4 and 6. Copper is the board file's only: `floor.py` and `route.py` no longer reproduce it (gen/pass4/README.md).

## Board
| Item | Value |
|---|---|
| Size | 213.4 × 65 mm, 1.6 mm, corners r 1.5 (the Gerber job says 213.5 × 65.1, with the outline line width) |
| Layers | 4: F.Cu / In1 GND plane / In2 GND (left) and +BATT (right, with a finger to the AFE) / B.Cu |
| Copper | 1 oz outer, **1 oz inner: required** (pass 9 N2: at 0.5 oz the BATT_IN neck by J203.5 melts at about the same I2t as F201). State it on every quote |
| Material | FR-4 TG150+ |
| Min track / space | 0.20 / 0.20 mm (U301's land pattern has one 0.12 mm gap, USB pegs 0.15) |
| Drills | 0.3 mm vias (453), 0.4 (26). **0.2 mm: 2 vias (BQ_MOSI at R509, one other) and the 12 holes of the ESP32 pad**: check the price step |
| Vias in pads | none (gate 0); tented both sides |
| Finish, colours | ENIG; **plain black** mask, white silk (Chris 2026-11-30) |
| Mask web | every pad gap ≥ 0.22 mm: "keep webs between 0.5 mm pitch pads, please confirm" |
| Thermal spokes | outer GND pours, 0.5 mm (1.0 on plated-through), full on Q802, U301, U501, U303, U1201, TVS, J202.5 |
| H201 | plated M3, CHASSIS, no mask on both pads; copper-free r 4.5. H202-H204 unplated |
| Silk | "BMS rev B 2026-11", 178 references |
| Fiducials | 3 global |
| Impedance control | none |
| Quantity | 5 assembled |

## Assembly
- Top side only, SMT first, then through-hole: J202-J208 (Mini-Fit Jr 5569, tin, pegs) and R911 (body 1-2 mm above the board). J601 and U501 are listed SMD; J601's shell legs are through-hole.
- K1101: reflow peak ≤ 240 °C, or fit by hand. U501: MSL 3.
- 179 placements, 69 BOM lines (68 parts + clips) since the fuses; earlier text said 177 placements, 66 BOM lines, every line with an MPN. No DNP parts. Not parts: TP*, H*, FID*, SG1301 (copper gap, no paste).
- CPL origin: outer edge of the board's lower-left corner, same as Gerbers and drills, KiCad rotations.
- Polarity to check against `bms-assembly.pdf`: D301, D302, D303, D902, D1201 (SMA); D401, D402, D404, D801, D1001 (SOT-23); D802, D1002 (SOD-123); U401 pin 1; J201 (contacts down).
- Ask for genuine ST USBLC6-2SC6 (U601).

## Before ordering
- DRC (refilled, all severities, parity) 0 / 0 / 0; ERC 0 errors, 1 pin_to_pin warning (U401.38); netlist diff against e08fe8f2: only the X2 and REG1 edits.
- **Not bounded or bench-only:** design/bench-checks.md (interlock first; OTP is mandatory before the coil can close; IMD calibration).
- J209 (box NTC connector) is out, confirmed by Chris (via ops, 2026-11-30).
- Known, accepted: REG1 0.586 mm from +BATT, DDSG 0.326 mm from REG2 at U401, C1203 without its own via, J601 0.55 mm inside the edge, PRE_PUMP and LED_DATA adjacent.
- Antenna: U.FL at pack (19.6, 11.3): buy a pigtail ≥ 250 mm.

## Quotes (5 assembled, USD, before shipping, duty and tax; no order placed, nothing in a cart)
| | Rev A (2026-11-30) | Rev B, NextPCB firm (2026-11-30, files of md5 7a54acfe) |
|---|---|---|
| Boards | 202.66 | 124.04 |
| Parts | 322.94 (77/77) | 309.64 (66/66 matched) |
| Assembly | 462.10 | 444.51 (setup 50, material 20, assembly 258.28, operation 116.23) |
| Subtotal | 987.70 | 878.19 |
| After the 200 promo | **787.70** | **678.19** |
| Time | 19-29 working days | 19-29 working days |

**Superseded (pass 9 N2: 1 oz inner is required; do not re-use this option set):** Options: TG150, 1.6 mm, plain black, white silk, 1 oz outer, 0.5 oz inner, ENIG 1 u", 0.2 mm drill, tented, 4/4 mil (the form set this from the file's 0.125 mm land-pattern gap inside U301), cross-outs accepted. Rev A's options were not recorded, so part of the difference is options. Longest leads: K1101 12-20 working days, others up to 7-18. Sponsorship: not on the form; nothing was sent to Zep.
PCBWay rev B, calculator only (2026-11-30, no files uploaded, "final price subject to review"): boards 117.70 + assembly 160.01, member -2.78, shipping 28.95 fully discounted: **274.93 USD + parts** (0.5 oz inner not checked in this quote: re-quote at 1 oz inner) (rev A 283.62 + parts). Entered 213.4 x 65, 66 unique, 169 SMD, 4 BGA/QFP, 8 through-hole; other options as left from rev A. **Submitted for review 2026-11-30** (ops go-ahead; Chris put the attestation under ops): saved to cart as W703793AS1P5 (board) and its assembly item, export/content note agreed, Gerbers, BOM and CPL of md5 7a54acfe uploaded. Status "Under Review (2)", Awaiting Payment 0, no checkout, no payment. PCBWay says 1-2 days; the parts price comes with that. Inner copper 1 oz and S1000H TG150 there, against 0.5 oz and "Random" TG150 at NextPCB.

## Mounting hardware (main-battery, 2026-11-30; board unchanged)
Posts under the board: **nylon** M3 hex, 5.0 AF. Top screws at H202, H203, H204: **nylon M3×10, no washer, head Ø5.6 (r 2.8)**. H201 alone is metal with its ring lug. **Do not fit steel screws or washers at H202-H204:** copper (+BATT on In2 at H202 and H204, GND elsewhere) starts 3.5 mm from the hole centre; **unfused BATT_IN (F.Cu) is 3.75 mm and LOAD_IN (B.Cu) 4.05 mm from H202's centre, so a 7 mm steel washer would sit 0.25 mm from unfused pack +: nylon only.** Rev C: 4.0 mm copper keep-out at all four holes.

## Fuses (F201, F202)
Solder two Keystone 3517 clips per fuse (BOM line "3517", 4 pcs), end stops outward. The fuses (0001.2511 in F201, 0001.2507 in F202) are then pushed into the clips by hand: do not solder them.

**PCBWay, board md5 066c80a9 (2026-12-01):** new cart item **W703793AS1P9** (boards) and **T-1P10W703793A** (assembly), files uploaded (gerbers, BOM, CPL, assembly drawing), state "Being reviewed" / "Subject to audit". Options read back: 4 layers, 213.4 x 65, 1.6 mm, S1000H TG150, 4/4 mil, 0.2 mm hole, black, white print, ENIG 1 u", tented, 1 oz outer, 1 oz inner, layers F/In1/In2/B, qty 5; turnkey, top side, 69 unique, 169 SMD, 4 BGA/QFP, 12 through-hole, no substitutes, 3517 clip note. Boards 117.70 + assembly 163.05 - 2.81 member, shipping 28.95 fully discounted = **277.94 USD before parts**, boards 4-5 days, assembly time not shown, review 1-2 days. Items W703793AS1P7/T-1P8 and W703793AS1P5/T-1P6 hold old files: do not order. Nothing ordered.
