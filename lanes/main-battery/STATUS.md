# main-battery status

Current task: iteration 2: 0 interferences with ties modelled, full check chain running; README + renders next; pcb routing BMS rev B.
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: fix what the check chain finds, ties in CAD, update renderers + stale docs, then reviewer pass 2.
Last result: iteration 2 geometry 0 interferences incl. 20 real cable ties; docs, spec and budget corrected for the pass-1 findings; cooling Ø6.1 fan holes 17.3 K.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
