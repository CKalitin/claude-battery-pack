# main-battery status

Current task: pass 8 (fuse board): quote OK, not OK to order; G1-G5 sent to pcb. CAD run in clearance/assembly; F202 moves to y 29 after it.
Blockers: pcb: G1-G5 on the BMS board, T2/T4 loops and FT5 fault current on the flex; vendors: PCBWay review, OptiFuse, Eaton, Docan, Zep
Next step: move F202 to y 29 in CAD and re-run; fresh reviewer on pcb's edited board; re-render when both pass; torque table.
Last result: run passes with no inline fuse holders: 0 interferences, all checks; tight leads 8 of 23 (were 11 of 26); B+ 104, LOAD+ 67, AC sense 119 mm (W3 178).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
