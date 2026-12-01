# main-battery status

Current task: full CAD run finishing (clearance, assembly); interlock review of the fuse board going; flex kept (Chris via pcb), T2/T4 loops and fuse fault current with pcb.
Blockers: pcb: flex-replacement options; vendors: PCBWay review, OptiFuse, Eaton, Docan, Zep
Next step: read the run and the review, forward the verdict to pcb; re-render the set when both pass; compare pcb's flex-replacement options; torque table.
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
