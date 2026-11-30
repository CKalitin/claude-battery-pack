# main-battery status

Current task: iteration 3 + BMS rev B schematic (174 parts, 70 unique, 9 connectors): harness updated (J9, J210 gone); full checks + renders running; independent schematic + CAD review (pass 3) running.
Blockers: none. Waiting: Docan (confirm LF105, quote says 314Ah), Zep (NextPCB sponsorship reply).
Next step: pcb updates schematic → independent electrical + CAD review (pass 3) → harness update. Fallback while waiting: docs and render review.
Last result: SCS total $1,828 (decks, bay plate, rear plate live); BMS simplified 200→174 parts, 78→70 unique, 11→9 connectors (pcb).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
