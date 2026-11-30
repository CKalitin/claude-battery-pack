# Front LED board: intent (draft 1, 2026-11-30; geometry from spec/interface.md §5 and cad/tower17.py)

Purpose: 309 RGB pixels behind the pack's front grille (SOC bar, digits, "WE WILL WIN" dark), and the air path out through it.

| Item | Value | From |
|---|---|---|
| Pixels | 309, (k + j) even, pitch 7.78125 mm, k 0-33, j 0-20, less 7 screws and the text | spec §5; re-counted ✓ 309 |
| Air holes | Ø6, (k + j) odd, 277 fit inside \|y\| 80 | tower17 `air_holes`; re-counted ✓ 277 |
| Outline | y ±80, z 36...300.9 (160 × 264.9 mm), 1.6 mm, notches at the shell screws | tower17 `_front_panel` |
| Standoffs | 4 × M3 at (±46.69, 102.25), (±46.69, 164.5), hole Ø3.4 | spec §5 |
| Heights | LED face ≤ 3.0 mm (diffuser gap, spacers on the standoffs); back 7.0 mm to the end plate below its top, free above | spec §5 |
| Power | 5 V (≈ 4.75 V at the board) from the BMS eFuse, 2.39-2.78 A limit; firmware cap 5 W typical, 10 W peak | led-link.md |
| Data | one line, 5 V, 100 Ω at the BMS, cable ≈ 196 mm | led-link.md, spec §4 |
| Connector | Mini-Fit Jr 2×2 0039300040, same pin map as J205: 1 5 V, 2 DATA, 3 GND, 4 GND; on the back, mates upward | owner rule "mini fits for everything" |
| Assembly | NextPCB PCBA (sponsored), 2 layers, minimum 0603 passives, black mask ⚠️ | owner-requirements §6; black and 0603 were for the BMS, taken as the default here |
| Environment | front = air exit; 80 °C LED limit (Inolux) | parts/led.md |

## Draft 1 status (hw/led_gen.py, hw/run_led.sh, not a release)
- Placement ✓ DRC 0: 309 pixels, 276 air holes (one, node (32,1), dropped under the header pads), header J1 at y −72.96, pin rows z 289.9 / 284.4, body y −77.85...−68.15 ✓ main-battery.
- Data: zigzag over row pairs on F.Cu; first run left 4 of 310 nets open. 5 V pour F.Cu + B.Cu bridges, GND plane B.Cu: in work.
- Header tails ≈ 1.9 mm ⚠️ into the 3.0 mm diffuser gap. Standoffs: nearest pad edge 8.55 mm from the hole centre (M3 spacer Ø5.5 has 5.8 mm clear).
- Schematic (hw/led_sch.py): 9 sheets, netlist = spec exactly, ERC 0 errors 0 warnings. Header position confirmed by main-battery.
- Not started: silk, review, fab files. Chain, DOUT_END test point: none.

## Routed draft (2026-11-30)
- DRC all severities: 0 errors, 0 open, 1 warning (J1 footprint differs from the library: its silk past the top edge was moved to B.Fab); 0 vias in SMD pads; board = schematic (312 nets). One data net uses the back layer; everything else is F.Cu. 5 V = F.Cu strips joined by 69 B.Cu bridges; GND = one B.Cu plane.
- Drop (hw/led_drop.py, 0.4 mm resistor grid, 35 µm, 2.0 A over 309 pixels): 5 V 36 mV worst, GND 3 mV.
- Not done: independent review, black mask and finish choice, fab files, BOM check at the fab, 240 °C reflow limit note.
