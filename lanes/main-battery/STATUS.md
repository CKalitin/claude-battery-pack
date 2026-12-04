# main-battery status

Current task: URGENT front-panel stop (Chris via ops): unlit light-pipe slot; fresh integration review + orphan sweep running, pcb helper on LED option A; one issue for Chris before 18:00 MST
Blockers: MB-31 (SCS) and PCB-22 held by the front-panel stop
Next step: on a harness quote reply, compare with MB-33 fallback; merge pcb parts into MB-28 when boards ordered; after 22:00 write docs/fuses.md
Last result: orders ready: MB-31 SCS 1,918.11 (2 cart edits by Chris), MB-30 McMaster 69.69, MB-32 Bolt Depot ≈86; MB-29 fuses ORDERED; MB-28 DigiKey held for PCB parts; harness: NextPCB/PCBWay quotes pending, fallback cart ready
Idle-ok: waiting on main-battery-review-frontstack (fresh reviewer) and pcb-frontpanel-led facts for the front-panel issue, due ≈ 14:45 MST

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
