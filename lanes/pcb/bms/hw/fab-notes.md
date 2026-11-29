# BMS board rev A: fab and assembly notes (PCBWay / NextPCB turnkey PCBA)

Generated package: `lanes/pcb/bms/hw/fab/` (by `gen/fab.py`): `bms-gerbers.zip` (Gerbers + Excellon PTH/NPTH + drill map), `bms-bom.csv`, `bms-cpl.csv`, `bms-schematic.pdf`, `bms-board.step`.

## Board
| Item | Value |
|---|---|
| Size | 140 × 65 mm, 1.6 mm, rounded corners r 1 mm |
| Layers | 4: F.Cu signals + GND pour / In1 GND plane / In2 +BATT plane / B.Cu signals + GND pour |
| Copper | 1 oz outer, 0.5 oz inner is acceptable (In2 carries ≤ 6.5 A for 75 ms; 140 mm wide plane) ⚠️ ask for 1 oz inner at no cost |
| Material | FR-4 TG150+ (board air up to 60 °C; AC05 precharge pulses) |
| Min track / space | 0.15 / 0.15 mm (one TI land-pattern gap 0.12 mm inside U301, inside PCBWay's 0.1 mm capability) |
| Min drill | 0.3 mm vias; 0.2 mm thermal vias inside the ESP32 and footprint EPADs |
| Finish | **ENIG** (0.5 mm TQFP-48, 0.5 mm FPC connector, WSON) |
| Solder mask / silk | any colour; Chris's choice ⚠️ (default green / white) |
| Impedance control | none required (USB 2.0 full speed, 12 Mb/s) |
| Quantity | **5 assembled** (Chris 2026-11-27) |

## Assembly
- Top side only. SMT reflow, then THT: J202–J209 (Molex Mini-Fit Jr 5569, tin) and R911 (Vishay AC05 axial, **mount the body 1–2 mm above the board** for cooling; leads 22.86 mm pitch).
- **K1101 (KEMET EE2-5TNUH-L): reflow peak ≤ 240 °C** (KEMET R7002 p. 7). Ask the fab to use a profile that respects it, or hand-solder it after reflow.
- ESP32-S3-WROOM-1U: MSL 3, bake if opened > 168 h.
- DNP: C601, C602 (USB EMI caps, placeholders). Test pads (TP*), mounting holes (H*) and the spark gap (SG1301) are not parts.
- Polarised parts to check on the CPL: D301, D902, D1201 (SMA), D401/D402/D404/D801/D1001 (BAS116 SOT-23), D802/D903/D1002 (SOD-123 zeners), D501 (LED), U401 pin 1, J201 (FPC, contacts down).
- Turnkey sourcing: every BOM line has a manufacturer MPN; all were active and stocked at DigiKey on 2026-11-29 except the two DNP 10 pF parts. Long-lead/single-source parts per `design/parts/README.md` (buy 5 + spares).

## Before ordering (open items)
- ⚠️ Chris: confirm the J2 pin map against his 8-pin shunt harness (sheet 2).
- ⚠️ Antenna: the U.FL coax route is 187 mm (main-battery v17), so buy a flex antenna with a ≥ 250 mm pigtail.
- Bench-only items (not blocking the order): `design/gates/phase1.md` "carried to the bench", plus the TP_REGIN fallback (B12).
