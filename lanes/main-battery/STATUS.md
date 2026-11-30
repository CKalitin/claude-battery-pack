# main-battery status

Current task: iteration 3: clearance + top-down assembly pass; last tie hole moved 6 mm, final chain + draft renders running; live SCS quotes of changed parts; then reviewer pass 3.
Blockers: Docan: confirm LF105 (quote says 314Ah), batch, test report. Zep (NextPCB): sponsorship + harness reply.
Next step: SCS live quotes (G10, rear plate, copper), reviewer pass 3 with inside renders.
Last result: iteration 3: real GV14 modelled, pass-2 blockers fixed, 0 interferences, webs ≥ 1.6 mm; full chain re-running. SCS: G10 .125 in stock, deck 1 live $146.76 (estimate was $78.91).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
