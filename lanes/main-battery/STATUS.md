# main-battery status

Current task: run 5 passed all checks (19:40 UTC); draft renders running; pcb local re-route of the layout fixes; next CAD batch: LED-lead tie height (lid gap 0.7), LOAD+ and AC-sense fuse holders, tight wires.
Blockers: none. Waiting: Docan (confirm LF105), Zep (NextPCB reply).
Next step: run 4 results → renders → independent mechanics review; layout review (running) → pcb edits → fab re-check. Fallback: remaining fuse holders, tight wires.
Last result: run 5: 0 interferences, all checks PASS (real BMS part positions, B+ holder tied, coax 169 mm); lid gap 0.7 at one tie head (tie-height cap added, unverified).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
