# main-battery status

Current task: inline fuses removed (Chris): fuses go on the BMS; CAD run going, pcb asked for F_B+ and F_LOAD+ on rev B.
Blockers: none. Waiting: pcb (fuses on BMS), OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: run result, renders, fresh review of this batch; SB175 orientation and quotes wait on others.
Last result: P3 261 mm (was 311), curl gone; last run 1 overlap (B+ lead vs its plug, waypoint error); everything else in that run was not finished.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
