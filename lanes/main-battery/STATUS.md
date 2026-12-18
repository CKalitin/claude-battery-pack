# main-battery status

Current task: make every harness orderable (MB-44): relay fix for C10/C11 (helper main-battery-relay-faston: TE 42563-2 flags; AC_SENSE placement asked of pcb), then design out the Klauke 41R8 (move C14 off node B).
Blockers: pcb: AC_SENSE decision (drop it or flag piggyback 151321-4).
Next step: answer Chris on MB-44 (which harnesses he builds; then tell pcb, adjust the quote and the build docs); MB-39/41/43 review; payments MB-30..33. Parked: rename main-battery-relay-faston → when claude.ai is signed in (ops 18 Dec: only Chris signs it in).
Last result: 18 Dec: relay model found wrong against TE V23134 Rev 0217 (pitch, 87 rotated, ear mount); flag receptacles fix the side pull; 41R8 unobtainable (Rapid back-order 8 Jan).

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
