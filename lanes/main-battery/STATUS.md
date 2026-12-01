# main-battery status

Current task: CAD run with F202 at y 29 going; pass 9 says the fuse board is OK to order after N1-N5 (with pcb); 3-week list docs/schedule.md.
Blockers: Chris: MB-5 order cells from Docan by 6 Dec?; MB-6 inverter buy or fallback?; pcb: N1-N5 on the BMS board; vendors: PCBWay review, OptiFuse, Eaton
Next step: read the run; post in MB-2; fresh look at N1-N3 after pcb edits; re-render (MB-1); act on MB-5/MB-6 answers.
Last result: run with BMS fuses (F202 at y 25) passes: 0 interferences, clearance and assembly PASS; pass 8: quote OK, not OK to order.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
