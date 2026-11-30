# main-battery status

Current task: overnight (Chris asleep, 10 h): module mounting iteration with sims + beautiful CAD and renders (spline wires).
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: finish cassette CAD + shock sim, full checks, then spline wires and studio renders.
Last result: cassette concept D47 (bent cell tray + 2 top rails replace the $193 G10 floor and frame; front datum, rear floats); FE: rails 18 g up / 11 g side to yield with no friction.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
