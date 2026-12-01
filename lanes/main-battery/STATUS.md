# main-battery status

Current task: check run clean so far (0 interferences, assembly finishing); the morning renders start from night.sh (about 3.5 h, target 07:00 Pacific).
Blockers: Chris: MB-11, coat the tray and rails? (default: not coated); vendors: Docan (MB-5), six inverter sellers (MB-6), PCBWay, OptiFuse, Eaton
Next step: post "Morning render set" (review) before 07:00 Pacific, incl. pcb board renders and dimensions; MB-11 answer; bends A2, LOAD+, P1a, P1b; weekly usage: stop at 82 %.
Last result: 0 interferences on the batch (charger mount, flex bfb4f6e4 at R 7, end-plate bumpers, B+ tie, LED fuse window); clearance and assembly still finishing.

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
