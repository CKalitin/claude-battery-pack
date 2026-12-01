# main-battery status

Current task: Re-rendering the v17 set (fuses on the board, shorter P3); vendor stock emails drafted for the inverter (MB-6), Docan email sent (MB-5).
Blockers: vendors: Docan reply (MB-5), TRC and MEAN WELL USA (MB-6), PCBWay review of the new BMS files, OptiFuse, Eaton
Next step: post renders in MB-1; Docan answers to MB-5; movement check again if Chris says yes to PCB-9 both-version; fresh mechanics review.
Last result: pack run with F202 at y 29: 0 interferences, clearance and assembly PASS; BMS 066c80a9 after pass 9 (N1, N3 checked), PCBWay new items under review, no order.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
