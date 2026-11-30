# BMS board rev B: fab and assembly notes (PCBWay / NextPCB turnkey PCBA)

Board `bms.kicad_pcb` md5 7a54acfe62cb41c3bfd69da63af60370, fab files from it (2026-11-30, `gen/fab.py`, which works on a copy). **Quotes only: no order without Chris.** Reviews: docs/reviews/chris-review-pass3, 4 and 6. Copper is the board file's only: `floor.py` and `route.py` no longer reproduce it (gen/pass4/README.md).

## Board
| Item | Value |
|---|---|
| Size | 213.4 × 65 mm, 1.6 mm, corners r 1.5 (the Gerber job says 213.5 × 65.1, with the outline line width) |
| Layers | 4: F.Cu / In1 GND plane / In2 GND (left) and +BATT (right, with a finger to the AFE) / B.Cu |
| Copper | 1 oz outer, 1 oz inner in the file's stack-up; 0.5 oz inner is acceptable (5.2 A for 75 ms, pass 4 §5) |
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
- 177 placements, 66 BOM lines, every line with an MPN. No DNP parts. Not parts: TP*, H*, FID*, SG1301 (copper gap, no paste).
- CPL origin: outer edge of the board's lower-left corner, same as Gerbers and drills, KiCad rotations.
- Polarity to check against `bms-assembly.pdf`: D301, D302, D303, D902, D1201 (SMA); D401, D402, D404, D801, D1001 (SOT-23); D802, D1002 (SOD-123); U401 pin 1; J201 (contacts down).
- Ask for genuine ST USBLC6-2SC6 (U601).

## Before ordering
- DRC (refilled, all severities, parity) 0 / 0 / 0; ERC 0 errors, 1 pin_to_pin warning (U401.38); netlist diff against e08fe8f2: only the X2 and REG1 edits.
- **Not bounded or bench-only:** design/bench-checks.md (interlock first; OTP is mandatory before the coil can close; IMD calibration).
- J209 (box NTC connector) is out, provisional until Chris confirms.
- Known, accepted: REG1 0.586 mm from +BATT, DDSG 0.326 mm from REG2 at U401, C1203 without its own via, J601 0.55 mm inside the edge, PRE_PUMP and LED_DATA adjacent.
- Antenna: U.FL at pack (19.6, 11.3): buy a pigtail ≥ 250 mm.

## Quotes
Rev A quotes (2026-11-30): NextPCB 787.70 USD + shipping, PCBWay 283.62 + parts. Rev B preliminary (unrouted copy, 174 parts, other board options unknown): NextPCB 692.34 + shipping. **Firm rev B quotes: pending.**
