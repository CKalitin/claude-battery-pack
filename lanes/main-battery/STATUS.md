# main-battery status

Current task: C13 wire routing is PAUSED (24 Dec, 03:27 UTC) for the game stream; continue only when ops says so, with cad/out_tower17/paused_route/resume.sh
Blockers: Chris: photo of the caliper fully closed, clamped length of the 8 cells, stud-to-stud distance, inverter continuity checks (MB-52). ops: no CPU-heavy work at all, one-process included, until it says continue (24 Dec, 03:38 UTC)
Next step: after ops says continue: finish the C13 routes, copy arcs_r.json and the C14 route in ear_route.json into cad/harness17_arcs.json, full run, routes and five lengths to pcb, antenna on the lid, new cart

Last result: C14 second wire fits with its own M5 bolt on the negative busbar (docs/harnesses.md); parts checked one by one, full run still to do

## Tracking (moved from issues MB-8 and MB-9, 2026-12-01)
- **Fuses on the BMS board:** B+ 5 A and LOAD+ 2 A on the board, no inline holders. Board 066c80a9 after pass 8 and 9; PCBWay re-quote USD 277.94 before parts, under review, no order; 1 oz inner copper required. Open: F202-out bench gate before the first close, current Schurter sheet, assembler pad limits.
- **22 Dec:** docs/schedule.md. Cells (MB-5), inverter (MB-6), BMS assembly time unknown at PCBWay, LED pixel lead 18 days, SCS 8-16 business days (order by about 3 Dec), no harness lead time.

- **Pass 10 fixes (was MB-7, closed):** documents done; CAD (flex outline, R 7, B+ post tie, coax) in the queued run; not done: A2, LOAD+, P1a, P1b bends, GV14 slack, torque rows (m2).

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
