# main-battery status

Current task: all power-lead routes found (every fuse and tool fits); routing them into the model, then the full check round (start by 08:50 UTC, else 09:50). Build steps and documents corrected from the five reviews of 24 Dec. Helpers buy-digikey and buy-others are completing the shopping lists.
Blockers: none for the work. Chris: do NOT pay any cart yet (MB-28, MB-30, MB-31, MB-32 are on hold: four sheet parts change and lines are missing)
Next step: carts and documents now (no CPU: Chris put firmware and brass-cylinder first tonight); replace body_half_A, body_half_B, mylar_cap, chg_bracket in the SendCutSend cart. When firmware and ops say both are done: finish.sh routing, full --alone round, commit, second round of reviewers, Blender set last

Last result: new check cad/foldcheck17.py folds every flat file and compares it with the model; it found both body halves wrong (fixed); all 23 flats pass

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
