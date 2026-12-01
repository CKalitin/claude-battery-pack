# main-battery status

Current task: pass 10 fixes: flex outline + R 7, B+ tied to a post and off the coax; CAD run queued behind the render.
Blockers: vendors: Docan (MB-5), a confirmed NTS-400P-112 (MB-6: TRC, MEAN WELL USA), PCBWay review of the BMS files, OptiFuse, Eaton; pcb: flex stiffener thickness
Next step: read the CAD run, post to MB-7; renders to MB-1; A2, LOAD+, P1a/P1b bends (pass 10 section 4).
Last result: pass 10: 1 blocker (harness doc, fixed), 7 majors; doc fixes committed; CAD before it: 0 interferences.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
