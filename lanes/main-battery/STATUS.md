# main-battery status

Current task: 22:00 orders: all main-battery orders ready (MB-30..33, MB-31 SCS re-quoted after MB-34 C2 at USD 1,903.55)
Blockers: Chris: pay the ready orders MB-30 (McMaster), MB-31 (SendCutSend: sign in or guest checkout), MB-32 (Bolt Depot), MB-33 (harness fallback); pcb: LED REV C (617)
Next step: check pcb LED REV C (617) against plate holes (features17 PENDING) and F1/buck placement vs rod ends; after 22:00 write docs/fuses.md
Last result: MB-34 C2 merged (6bcc1da), reviewed; SCS cart 21 lines USD 1,903.55; MB-31 back to review
Idle-ok: orders ready; waiting on Chris to pay MB-30..33 and on pcb LED REV C (617) for the plate-hole check; usage budget: order-critical only until midnight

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
