# main-battery status

Current task: run again after lug fixes (INV lug off the fuse lift-out, node-B lugs back to 90° with wide loops); pcb flex electrical design started, interfaces sent.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: run result; next batch: flex spine to y +17 (pcb idea), LOAD+ holder, lid stowage; pcb flex electrical design.
Last result: BMS rev B 7a54acfe: F1–F3 applied; I re-ran DRC with refilled zones 0/0/0, parity 0; X2–LOAD+ track gap 1.10 mm (pads by DRU 1.0); quotes next, no order.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
