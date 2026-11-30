# main-battery status

Current task: iteration 4 PASSES all checks; draft renders running; pcb applying layout-review fix list (L1–L5); my items: coax from the real U.FL spot, B+ holder tie, remaining fuse holders.
Blockers: none. Waiting: Docan (confirm LF105), Zep (NextPCB reply).
Next step: run 4 results → renders → independent mechanics review; layout review (running) → pcb edits → fab re-check. Fallback: remaining fuse holders, tight wires.
Last result: run 4: 0 interferences, holes/webs/clearance/assembly PASS (2026-11-30 19:17 UTC). Layout review pass 4: 0 blockers, 6 majors, fix list.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
