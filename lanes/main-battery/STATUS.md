# main-battery status

Current task: MB-27 simplified PCBWay email (reviewer checking); PE leads re-route (helper); then fresh PE review, SCS re-quote
Blockers: Chris: MB-27 OK to send the PCBWay harness quote email
Next step: harness re-quote when pcb sends the bundle (NextPCB resubmit + PCBWay); morning: fresh mech-review of PE bond f960fca (assembly order changed: plates prepared loose, rear plate after the module), then SCS re-quote
Last result: 69f08e1 CLEAN: spring washers in every PE stack, w_pe_bf 4.06 × OD (cut stays 110); helper re-routing 5 more PE leads to ≥ 3 × OD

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
Idle-ok: waiting on helpers (MB-27 email reviewer, PE lead re-route); resumes when they report
