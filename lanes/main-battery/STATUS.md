# main-battery status

Current task: run with LED header at -72.96, P3 clear of the fuse lift, flex spine +17 (checks in progress); pcb LED board routing.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: run result; next batch: flex spine to y +17 (pcb idea), LOAD+ holder, lid stowage; pcb flex electrical design.
Last result: last finished run: 0 interferences, all clearance PASS but fuse lift-out (P3 50 mm3, fixed); P2/P4 bends 2.2+ × OD; A2 outlet lead still 0.8.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
