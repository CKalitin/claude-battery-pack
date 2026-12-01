# main-battery status

Current task: D53 v16-lite re-run (deck web 1.88 fixed, stale tray / rail DXFs removed); MB-13 fan choice and MB-5 reply pending.
Blockers: Chris: MB-5, send the email to Docan; vendors: six inverter sellers (MB-6), PCBWay, OptiFuse, Eaton
Next step: read the v16-lite run, fix failures, post parts / price / height in MB-11; tell pcb (rods moved to z 51/142, cable lengths); re-render.
Last result: MAIN CLEAN (574152d, 13:55 UTC): 0 interferences, all rules; 7 of 23 leads under 3 x OD: P3 1.5, P1a 2.0, P4 2.0, P1b 2.2, P2 2.4, B+ 2.8, LOAD+ 2.8. P3 lug-angle try reverted (gain 0.1, blocked a fuse). STL files on disk (out_tower17) are from the failed try: re-export before any render.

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
