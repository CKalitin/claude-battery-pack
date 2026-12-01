# main-battery status

Current task: bend batch (P1a, P1b, P3, LED) running alone through heavy-run; P2 and P4 stay listed (2.3 and 2.4 x OD).
Blockers: Chris: MB-5, order the Docan cells (studs look too tall, ask again first?); MB-11, coat the tray and rails?; vendors: six inverter sellers (MB-6), PCBWay, OptiFuse, Eaton
Next step: h5 copy: move the rear wall-tab row (rods clash when the rear floats 2.8 mm); P1a, P1b, P3 bends; MB-5 / MB-11 answers; vendor replies. Weekly usage: stop at 82 %.
Last result: MAIN: full run CLEAN (0 interferences, + to - 10.9, webs, assembly; 8 of 23 leads under the bend rule). H5 copy (415.5 mm, 20 mm standoffs): 0 interferences, assembly PASS, 1 FAIL (rear rods vs wall tabs at 2.8 mm float).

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
