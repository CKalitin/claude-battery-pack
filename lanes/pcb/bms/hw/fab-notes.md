# BMS board rev A: fab and assembly notes (PCBWay / NextPCB turnkey PCBA)

Generated package: `lanes/pcb/bms/hw/fab/` (by `gen/fab.py`):
- `bms-gerbers.zip`: Gerbers, Excellon PTH/NPTH drills and drill map.
- `bms-bom.csv` and `bms-cpl.csv`.
- `bms-assembly.pdf`: every designator, pad outlines and polarity marks, DNP crossed out.
- `bms-schematic.pdf` and `bms-board.step`.

Reproduce the board: `gen/pcb_build.py` → `route.py` → `finish.py` → `ripup.py` (re-runs `finish.py`) → `widen.py` → `trunk.py` → `silk.py` → `route.py drc` (includes the `viapad.py` via-in-pad gate: must be 0) → `fab.py` (decision B16).

## Board
| Item | Value |
|---|---|
| Size | 140 × 65 mm, 1.6 mm, rounded corners r 1 mm |
| Layers | 4: F.Cu signals + GND pour / In1 GND plane / In2 +BATT plane (1 mm back from the edge) / B.Cu signals + GND pour |
| Copper | 1 oz outer. 0.5 oz inner is acceptable: In2 carries ≤ 6.5 A for 75 ms across a 140 mm-wide plane. ⚠️ Ask for 1 oz inner at no cost |
| Material | FR-4 TG150+ (board air up to 60 °C; AC05 precharge pulses) |
| Min track / space | 0.15 / 0.15 mm. One TI land-pattern gap is 0.12 mm, inside U301 (the +5V sense escape); PCBWay's capability is 0.1 mm |
| Min drill | 0.3 mm vias (0.4 mm on power classes). 0.2 mm: 12 vias in the ESP32 module's EPAD (from its footprint) and 0.5/0.2 mm dog-bone vias in a few crowded spots (PCBWay min drill 0.2, annular ring 0.15). POFV (above) plugs the EPAD vias too |
| Vias in pads | ⚠️ **18 vias sit inside SMD pads** (2026-11-30, after the J202 re-route; the board before it re-checked at 21, not the 20 written here earlier) (crowded spots Freerouting packed; 191 others were moved out, decision B16). Listed by `gen/viapad.py`. Either order **resin-filled, capped vias (POFV / via-in-pad plating, IPC-4761 type VII) for the whole board** (this also covers the ESP32 module's 0.2 mm EPAD vias), or re-place around U401/U501/U601 and re-route until `viapad.py` reports 0. Open vias in these pads would starve the joints. **Chris decides** (POFV costs extra) |
| Finish | **ENIG** (0.5 mm TQFP-48, 0.5 mm FPC, WSON). **Select it on the order form**: the Gerber job file says "None" (no stackup is defined in the board) |
| Solder mask / silk | Any colour; Chris's choice ⚠️ (default green / white). Vias tented both sides |
| Fiducials | 3 global: ⌀1 mm copper, ⌀2 mm mask (FID1–FID3, board-only, not in the BOM or CPL) |
| Impedance control | None required (USB 2.0 full speed, 12 Mb/s) |
| Quantity | **5 assembled** (Chris 2026-11-27) |
| Revision | A (silk: "Claude battery pack BMS rev A 2026-11"; Gerber job file "A") |

## Assembly
- **Sides and order:** top side only. SMT reflow first, then the through-hole parts:
  - J202–J209: Molex Mini-Fit Jr 5569, tin.
  - R911: Vishay AC05 axial, leads 22.86 mm pitch. **Mount the body 1–2 mm above the board** for cooling.
- **K1101 (KEMET EE2-5TNUH-L):** reflow peak ≤ 240 °C (KEMET R7002 p. 7). Ask the fab to use a profile that respects it, or to hand-solder it after reflow.
- **ESP32-S3-WROOM-1U:** MSL 3. Bake it if the bag has been open > 168 h.
- **Not fitted, and items that aren't parts:**
  - DNP: C601 and C602 (USB EMI caps, placeholders).
  - Not parts: test pads (TP*), mounting holes (H*), fiducials (FID*) and the spark gap (SG1301, copper only).
- **CPL:** origin at the board's lower-left corner. That is the outer edge of the Edge.Cuts line, 0.05 mm outside the nominal corner. Same origin as the Gerbers and drills. KiCad rotation convention.
- **Polarised parts to check against `bms-assembly.pdf`:**
  - SMA diodes: D301, D902, D1201.
  - BAS116 (SOT-23): D401, D402, D404, D801, D1001.
  - SOD-123 zeners: D802, D903, D1002.
  - D501 (LED); U401 pin 1; J201 (FPC, contacts down).
- **Turnkey sourcing:** every BOM line has a manufacturer MPN. All were active and stocked at DigiKey on 2026-11-29, except the two DNP 10 pF parts. Long-lead and single-source parts are listed in `design/parts/README.md` (buy 5 + spares).

## Current-carrying copper (checked in the phase 4 layout review)
- **GV14 coil:** J203 +BATT → In2 plane → J204 → GV14_X2 → Q801 → GV14_MID → Q802 → GND. COIL class 2.0 mm where it fits, with 4 GND vias at Q802's source. Q801's source faces Q802's drain, so GV14_MID is a short link on F.Cu.
- **+5V LED rail:** a 0.8 mm trunk (each layer change a pair of 0.4 mm-drill vias) from the buck output caps to the eFuse U1201, ≈ 37 mΩ: 74 mV and ≈ 10 K rise at 2 A. Branches to logic loads (< 0.1 A) are 0.15–0.6 mm.
- **VBUS:** J601 → U302: see `route-work/review/nets.csv` (re-review r4: ≈ 85 mΩ, 31–43 mV at 0.37–0.5 A). The LDO keeps ≥ 0.6 V of headroom from a 4.4 V VBUS.
- **Buck (U301) PGND:** joined by solid copper to C301 and C302/C303, with GND vias at the bar end, at C301–C303 and at C305/C306 (TI SNAS875E §8.4.1.1).

## Before ordering (open items)
- ⚠️ Vias in SMD pads (18): Chris chose more layout time (2026-11-29); POFV stays the fallback (Board table, 'Vias in pads').
- One DRC warning is accepted: a 0.16 mm neck where three /BOARD_NTC_ADC tracks meet (an ADC input, µA): connection width only, no clearance issue.
- ⚠️ **Antenna:** the U.FL coax route is 187 mm (main-battery v17), so buy a flex antenna with a ≥ 250 mm pigtail.
- **Mis-plug (main-battery's reach check, 2026-11-29):**
  - J206 is a 2×3 (0039300060), so the J203 2×2 power harness can't mate with the charger relay in either direction.
  - J203 and J205 (both 2×2) are out of each other's harness reach in the pack.
  - The 2×1 harnesses (J204/J207/J208/J209) are passive, so a swap gives a wrong reading or a blown B+ fuse.
  - Each header has a silk label.
- **Bench-only items** (not blocking the order): `design/gates/phase1.md` "carried to the bench", and the TP_REGIN fallback (B12).
