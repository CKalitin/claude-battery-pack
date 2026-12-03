# main-battery status

Current task: independent review pass 11 of my recent work (helper running); lid parts helper running.
Blockers: Docan (Amy): invoice + arrival date (MB-5); inverter sellers: date (MB-6, cut-off 15 Dec)
Next step: after review pass 11: fix its findings; then model the lid parts (outlet cutout 24.5x24.5, snap-in so no screw holes, depth with FASTONs ~37/40 mm), tell pcb (C07/C15-17 terminals; J8 wetting current for a silver button), full run.
Idle-ok: Chris on MB-16, MB-6, Docan order (his); inverter sellers
Last result: CLEAN with pack+ step bend reliefs (tag v17-step-clean); NextPCB quote requests for 16 cables submitted (MB-18).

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
