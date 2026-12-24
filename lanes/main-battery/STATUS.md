# main-battery status

Current task: orders and documents while firmware uses the processor; the SendCutSend cart holds all corrected parts (USD 1,875.74 once the 21 old lines are out). Second review of the cut files started. Helpers buy-digikey (building the cart) and buy-others (last prices) are working
Blockers: routing, the full check round and renders wait for ops' go-ahead (firmware first, then a 20 min platform test). Chris: do NOT pay any cart yet (MB-28, MB-30, MB-31, MB-32 are on hold)
Next step: on ops' go-ahead: cad/tools17/finish.sh (routing), full --alone round, commit, second round of reviewers, lift the holds, Blender set last (gpu-render)

Last result: all 23 cut files uploaded and equal to the design files; fastener check passes with the new torque drivers; interim commit 6f4b98c8 pushed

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
