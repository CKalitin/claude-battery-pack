# main-battery status

Current task: review pass 2 of iteration 2 (agent reading) + draft Blender renders; then iteration 3 on its findings. pcb routing BMS rev B.
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: act on pass-2 findings; harnesses.md lengths; SCS upload check of changed parts.
Last result: iteration 2 passes every check (interference 0 with ties, clearance, 2.8 mm rear float, top-down assembly); SCS est. $1,715 (was $1,792).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
