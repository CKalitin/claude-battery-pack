# main-battery status

Current task: makers' installation rules (docs/maker-rules.md + cad/makers17.py, ops rule 2026-12-06): built, independent Opus review running; orders still wait on Chris to pay
Blockers: Chris: pay MB-30 McMaster, MB-31 SendCutSend (sign in or guest checkout), MB-32 Bolt Depot, MB-33 harness fallback. Lead times quoted on 4 Dec (SCS in hand Dec 15) now slip day for day
Next step: fix the review's findings in maker-rules.md, re-run makers17.py, close the ledger row; then idle until Chris pays (15 Dec inverter cron e81a74f4 set)
Last result: makers17.py PASS (92 bought lines covered, 39 rows: 19 PASS, 20 OPEN; 3 controls rejected; --release fails on 23 OPEN), commit f4494cc; J601 USB-C plug reach 35.7 mm clear (1419dc3)
Idle-ok: waiting on Chris to pay MB-30..33; nothing main-battery owns moves before he pays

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
