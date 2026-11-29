# main-battery status

Current task: BMS goes Mini-Fit (Chris via pcb): gave pcb the envelope x −105…+80, y −20…+45, board lowered 2 mm; waiting on its placement proof. Facet B/D pick pending.
Blockers: Chris: pick facet method B (8 mm taller) or D (same height, notched end plates; recommended); confirm the email-style rule wording (The X: lines + call offer). pcb: Mini-Fit placement + connector coords. Zep (NextPCB): sponsorship + harness reply.
Next step: on pcb's coords, update tower17/harness17 (board, bridge, 1 mm standoffs, THT slots), re-run all checks, spec §4.
Last result: shunt bolts M8 recorded; Docan email was sent by Chris 2026-11-28; email-style memory saved.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
