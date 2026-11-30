# main-battery status

Current task: iteration 3: BMS interface lock + electrical simplification with pcb (202→169 parts) before routing; final checks + renders queued (heavy-run).
Blockers: none (Chris: optional — keep 2 extra flex NTCs? J209 cut provisional, keep H5 AC sense as pcb says). Docan: confirm LF105 (quote says 314Ah). Zep (NextPCB): sponsorship reply.
Next step: pcb updates schematic → independent electrical + CAD review (pass 3) → harness update. Fallback while waiting: docs and render review.
Last result: SCS live total $1,828 (G10 .125 back in stock, decks + rear plate live); iteration 3 final interference 0, clearance and assembly re-run pending.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
