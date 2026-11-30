# main-battery status

Current task: iteration 4 run 4 (deck 1 back to ±79, B+ lead fixed): full chain; pcb on board route 4.
Blockers: ops: system low on memory stopped the iteration 4 check chain (run 4); needs a go-ahead to restart. Waiting: Docan (confirm LF105), Zep (NextPCB reply).
Next step: run 4 results → renders → independent review pass 4 (mechanics + routed board). Fallback: remaining fuse holders, tight wires, EVE cell-orientation rule.
Last result: side-load FE: 0.08–0.44 mm lean, ≈ 2.9 g to yield; no fix needed. Iteration 4 run 3: 2 overlaps left (fixed for run 4).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
