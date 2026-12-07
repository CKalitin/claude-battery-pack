# main-battery status

Current task: all main-battery orders ready since 4 Dec, waiting on Chris to pay; maker-rules check done (6207f5f)
Blockers: Chris: pay MB-30 McMaster, MB-31 SendCutSend (sign in or guest checkout), MB-32 Bolt Depot, MB-33 harness fallback. Lead times quoted on 4 Dec (SCS in hand Dec 15) now slip day for day
Next step: fresh session: recreate crons (HANDOFF top section); 08:07 MST Dec 7 start the maker-rules OPEN-row queue (1 Sonnet helper, ≤ 3 weekly points); Chris's payments/replies first
Last result: flex tap = bare ISO 7380 M3×5 head, no washer (pcb §15); D14 out of BOM and Bolt Depot cart (40.29), review-flextap PASS, posted MB-32 (d4dbd7d)
Idle-ok: overnight per ops until 08:00 MST 7 Dec; orders wait on Chris to pay MB-30..33; maker-rules OPEN-row queue starts 08:07 (recreate the cron on boot)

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
