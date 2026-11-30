# main-battery status

Current task: Chris: flex + plug-in ergonomics. New flex path outside the deck edges (no G10 slots, 2 bends), every tight lead re-slacked, plug audit; run queued. pcb local re-route continues.
Blockers: none. Waiting: Docan (confirm LF105), Zep (NextPCB reply).
Next step: run 4 results → renders → independent mechanics review; layout review (running) → pcb edits → fab re-check. Fallback: remaining fuse holders, tight wires.
Last result: plug audit: all board plugs 89–100% visible; inverter plugs sit under the board (bench-plugged); J3/J4 2.9 mm apart. 18 of 26 leads bend under 3 × OD (before this batch).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
