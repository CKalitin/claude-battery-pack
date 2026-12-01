# main-battery status

Current task: review pass 7 (mechanics + looks) running on the run that passed; last renders finishing; LED board at pcb review.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: after the renders finish, fresh mechanics reviewer (pass 7: flex, deck-2 module, tie + holder, looks); then re-run with the diffuser fix; LOAD+ holder, lid leads, A2.
Last result: bend report made fair (single-wire rule for loose bundles): 12 of 26 under 3 × OD; worst A2 1.2, LOAD+ b 1.5, P3 1.6.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
