# main-battery status

Current task: building a taste dossier from Chris's own words, then a reviewer agent that goes through each iteration of the whole pack + BMS board.
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: reviewer pass 1; cut metal and fasteners; board placement/routing review with pcb.
Last result: cassette module mount (D47), 0 interferences, SCS $1,792 (live quotes), spline harness, FE + shock sims in docs/module-mounting.md.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
