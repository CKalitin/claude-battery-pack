# main-battery status

Current task: v17 matches pcb's BMS rev A (e466004); waiting on Chris's facet pick.
Blockers: Chris: pick facet method B (8 mm taller) or D (same height, notched end plates; recommended); confirm J2 shunt pin order (1 +5V, 2 NSS, 3 SCK, 4 MOSI, 5 GND, 6 MISO, 7 OC, 8 spare); confirm the email-style rule wording. Zep (NextPCB): sponsorship + harness reply.
Next step: after the VM restart (ops, RAM 11 → 6 GiB): apply the facet pick as the v17 default and re-run all checks, one job at a time.
Last result: J6 THT slot matched to pcb's mech report (x −72.2…−59.8); H5 fused, J6 keyed 2×3; 0 interferences, clearance + assembly PASS; SCS $1,832.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
