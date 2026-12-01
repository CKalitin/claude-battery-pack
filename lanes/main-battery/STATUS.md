# main-battery status

Current task: two queued checks: (1) A2 and LOAD+ bends on the main model; (2) a copy (~/.cache/h5) with 20 mm deck standoffs for tall cell studs (pack 5 mm taller, 415.5 mm; terminal to deck 18.0 mm instead of 13.0).
Blockers: Chris: MB-5, order the Docan cells (studs look too tall, ask again first?); MB-11, coat the tray and rails?; vendors: six inverter sellers (MB-6), PCBWay, OptiFuse, Eaton
Next step: read both runs; P1a, P1b bends; MB-5 and MB-11 answers; vendor replies. Weekly usage: stop at 82 %.
Last result: CORRECTION: the 08:38 run had 1 failed rule I missed (deck-2 web 1.50 < 1.6); cause fixed in cad/run_summary.py (every failing line, missing stages; used by cad/full_run.sh and night.sh, docs/mech-process.md 8); web re-run going; A2 fixed, LOAD+ 2.8 x OD.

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
