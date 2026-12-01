# main-battery status

Current task: iteration 5 on pass 7: LED board 3 mm forward (rods touched it), feet, G10 hole, assembly directions; full run queued.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: after the renders finish, fresh mechanics reviewer (pass 7: flex, deck-2 module, tie + holder, looks); then re-run with the diffuser fix; LOAD+ holder, lid leads, A2.
Last result: review pass 7: 1 blocker (rod ends on the LED board, 0.000 mm), 6 majors; my LED clearance check could not fail, rewritten with real distances.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
