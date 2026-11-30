# main-battery status

Current task: iteration 4: hex pockets + serrated-flange bolts instead of carriage bolts, SB175 neck holes, B+ fuse holder on the BMS post; rebuild and checks running; pcb on E1-E4.
Blockers: none. Waiting: Docan (confirm LF105), Zep (NextPCB sponsorship reply).
Next step: finish iteration 4 checks; side-load case (module to walls): simulate floor + find a 0-part stop inside the ±79 rule (deck 1 at ±85 breaks it, lip opening is ±83.15); pcb E1-E4 then routing. Fallback: side-load FE, SB175/G10 creep write-up, remaining fuse holders, tight wires.
Last result: review pass 3: schematic 0 blockers, 4 majors (sent to pcb); mechanics NOT orderable: carriage bolts in round holes, SB175 contact neck needs Ø8.3, fuse holders unheld.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
