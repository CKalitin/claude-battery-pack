# main-battery status

Current task: CAD run with F202 at y 29 going; second fresh reviewer on pcb's edited fuse board (de192068). Issues MB-1 renders, MB-2 fuses, MB-3 flex.
Blockers: main-battery-review-fuses-2: pass 9 verdict; pcb: round-pad ring and fab limits, flex untested limits; vendors: PCBWay review, OptiFuse, Eaton, Docan, Zep
Next step: read the run and pass 9, forward to pcb, post in MB-2; re-render when both pass (MB-1). Torque table done (docs/torque.md), 3 unknowns: SB175 studs, Tesla shunt thread, Eaton MRBF sheet.
Last result: run with BMS fuses (F202 at y 25) passes: 0 interferences, clearance and assembly PASS; pass 8: quote OK, not OK to order.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
