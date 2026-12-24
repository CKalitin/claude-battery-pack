# main-battery status

Current task: MB-52 redesign after two final reviews (both NOT RELEASABLE): inverter mount, C13/C14 doubled, cell thickness 36.35 (EVE rev E) vs 36.7, Mylar cap holes, G10 floor slots
Blockers: Chris: cell stack measurement and inverter continuity checks (MB-52); SCS, MB-44 and MB-48 on hold
Next step: inverter on 3.0 mm spacers (tested in a scratch copy; BMS tails cut to 0.7 mm gives 7.3 mm) together with its plugs and the doubled C13/C14, tie holes for those leads; then full run, routes to harness, new cart

Last result: 24 Dec stack fixes: clearance PASS (pack- bar now 8.4 mm from the rear end plate); interference check hung in my new parallel code, rewritten, re-running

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
