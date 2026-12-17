# main-battery status

Current task: MB-41 done (control-board circuit diagram PDF + WAGO renders, set to review); waiting on Chris payments MB-30..33, MB-37; PCBWay MB-27
Blockers: Chris: pay MB-31 SendCutSend (USD 1,903.55), MB-30 McMaster, MB-32 Bolt Depot, MB-33 harness fallback
Next step: answer Chris on MB-41 if he comments; otherwise vendor/payment waits per HANDOFF
Last result: docs/control-board/control-board.pdf (20 pp, 15 netlist-checked figures, PASS on 197 parts), posted on MB-41, commit 586b85fc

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

Idle-ok: ops lean-budget order 17 Dec; MB-41 in review, rest waits on Chris payments (MB-30..33, MB-37) and PCBWay (MB-27); until 08:00 or Chris replies
