# main-battery status

Current task: H5 AC-sense tap gets a 1 A inline fuse (pin 30 is pack + when the relay closes); answered pcb on 2×2 header keying (J3↔J6 swap could short the pack: suggested J6+J7 → one 2×3).
Blockers: Chris: pick facet method B (8 mm taller) or D (same height, notched end plates; recommended); confirm J2 shunt pin order (1 +5V, 2 NSS, 3 SCK, 4 MOSI, 5 GND, 6 MISO, 7 OC, 8 spare); confirm the email-style rule wording. Zep (NextPCB): sponsorship + harness reply.
Next step: finish H5 fuse checks; wait on pcb's keying choice; then the facet pick.
Last result: BMS tall parts + U.FL from pcb modelled; 0 interferences, clearance + assembly PASS; SCS $1,832.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
