# main-battery status

Current task: pass 7 items still open: SB175 flat side, flex outline in CAD, slack, LOAD+ holder, motto; waiting on quotes.
Blockers: none. Waiting: OptiFuse (Cynthia Velazco) and Eaton (Mansij) replies to the fuse emails (sent by ops 2026-11-30); Docan (confirm LF105); Zep (NextPCB); PCBWay price review.
Next step: after the renders finish, fresh mechanics reviewer (pass 7: flex, deck-2 module, tie + holder, looks); then re-run with the diffuser fix; LOAD+ holder, lid leads, A2.
Last result: FULL RUN PASSES (2026-12-01 00:57 UTC) on the pass-7 fixes: 0 interferences, holes, webs, clearance (rods–LED 3.00), assembly sweep. Files in scs_dxf match this run.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
