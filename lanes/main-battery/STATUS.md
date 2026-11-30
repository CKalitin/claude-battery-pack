# main-battery status

Current task: iteration 3 on review pass 2: real GV14 outline (turned 45°), deck-2 tie holes, SB175 retention, G10 stock, fan tap, rod nuts.
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: rebuild + checks with datasheet asserts for purchased parts, then pass 3.
Last result: pass 2 found the modelled contactor is not the real part (flange axis, barrier): iteration 2 is NOT orderable although every script passed; docs/reviews/chris-review-pass2.md.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
