# main-battery status

Current task: full run with flex outside the decks, SB175 D-hole (Anderson p.59), re-slacked leads, plug + bend audits; pcb completion queued.
Blockers: none. Waiting: Docan (confirm LF105), Zep (NextPCB reply).
Next step: run results → fix list; bolt retention, stowed slack (GV14, lid loops), heavy-lead ties; interlock re-check when pcb sends the board.
Last result: flex2 run: flex path, new SB175 D-hole built; 2 overlaps left (P4 and AC-sense wires vs ties); bends 16 of 26 still under 3 × OD (tight at the lugs, slack alone does not help).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
