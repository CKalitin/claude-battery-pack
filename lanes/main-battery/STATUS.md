# main-battery status

Current task: v17 harness safety pass done (H5 fused, J6 keyed 2×3); waiting on Chris's facet pick.
Blockers: Chris: pick facet method B (8 mm taller) or D (same height, notched end plates; recommended); confirm J2 shunt pin order (1 +5V, 2 NSS, 3 SCK, 4 MOSI, 5 GND, 6 MISO, 7 OC, 8 spare); confirm the email-style rule wording. Zep (NextPCB): sponsorship + harness reply.
Next step: apply the facet pick as the v17 default and re-run all checks; update v17 if pcb's mech report moves anything.
Last result: H5 AC-sense gets a 1 A ATM holder 42 mm from relay pin 30 (W3); J6 = 2×3 0039300060 from pcb (keyed vs J3/J5); 0 interferences (ALLOW 32/32), clearance + assembly PASS; SCS $1,832.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
