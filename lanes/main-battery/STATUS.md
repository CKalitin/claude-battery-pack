# main-battery status

Current task: facet method D is the v17 default; module lengthways stop proposed to Chris.
Blockers: Chris: OK to add a lengthways stop for the module (longer G10 frame ends, no new part)? Zep (NextPCB): sponsorship + harness reply. Docan + Full Battery: cell quotes.
Next step: design the module stop, then spec §3/structure/cooling updates, SCS re-quote.
Last result: facets F 15 (D), frame fixed to one piece, lid button/outlet moved for the bend rule; 0 interferences, clearance + assembly + DFM PASS; SCS $1,814.

## Teammates
- cad-tower17: finished (v17 pushed), shutdown requested.
- main-battery-shunt-connector: finished and shut down.

- **Key decisions so far (with reasons):**
  - Cells are the dominant constraint: nothing goes outside the module footprint (Chris).
  - Separate BMS board; the front zone is for the LED board only (Chris).
  - Charger internal, ≥ 17 A. Inverter: combined > internal ≥ 300 W > USB-C last resort (Chris).
  - GV14 contactor kept (Chris).
  - **D39: option D picked (NPB-360-12TB + NTS-400P-112 + 40 mm fan), no USB-C** (Chris 2026-11-27). Charger stop = NPB-360 + N.O. DC relay. BMS scope confirmed (owner-req §5).
