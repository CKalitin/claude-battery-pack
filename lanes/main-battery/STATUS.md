# main-battery status

Current task: v16 facet look (B/D built and rendered, waiting on Chris); recorded the shunt bolts as M8 (Chris 2026-11-28).
Blockers: Chris: pick facet method B (8 mm taller) or D (same height, notched end plates; recommended); shunt harness end Micro-Fit 3.0 or Mini-Fit Jr; confirm the email-style rule wording (The X: lines + call offer). Zep (NextPCB): sponsorship + harness reply.
Next step: make the chosen variant the v17 default, re-run all checks, BOM/flats, update spec + decisions.
Last result: shunt bolts M8 recorded in tesla-shunt.md, decisions, harnesses, owner-req; shunt-repo patch in ~/outbox/shunt-m8.patch for ops to push.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
