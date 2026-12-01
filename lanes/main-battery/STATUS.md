# main-battery status

Current task: P3 sweep + B+ bend run; waiting on Chris (H5: resistor instead of the AC-sense fuse), quotes and replies.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: run result, renders, fresh review of this batch; SB175 orientation and quotes wait on others.
Last result: FULL RUN PASSES (2026-12-01): 0 interferences, every check; B+ lead 128+66 → 64+46 mm, no hoop, LOAD+ and B+ holders tied; B+ b bend 1.1 × OD at J3.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
