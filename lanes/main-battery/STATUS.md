# main-battery status

Current task: none tonight; restarted on the new rules, 41R8 design-out done (run j CLEAN)
Blockers: Chris: erase old versions from the public history (MB-51), stud height (MB-49, ~21 Dec), label style (MB-50)
Next step: 20 Dec: put the SCS prices back (HANDOFF), then ring-end bends (C14 1.1, C12 2.3 x OD) and the antenna stub swap (PCB-36) in one run, then docs (harnesses, crimps, BOM), then MB-48 relay bends
Idle-ok: ops stopped work for the night (usage); resume in the morning of 20 Dec
Last result: vendor mail, order details and SCS prices out of the current public files (MB-51); before that, run j CLEAN (41R8 out, MB-44)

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
