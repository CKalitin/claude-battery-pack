# pcb status

Current task: BMS: fixing re-review B1 (vias in SMD pads): r6 with via_at_smd off still 179 (Freerouting ignores it); clearing room around the 28 stuck vias on the dog-boned r4 board
Blockers: none
Next step: finish/ripup/widen/trunk/silk, DRC 0 + via-in-pad 0, fab, quick re-check by the reviewer (ordering NOT done; needs Chris)
Last result: r5 (fanout off) still 192 in-pad vias + 10 unrouted; dogbone.py moved 183 of 211 on r4 with DRC 0 but 28 crowded ones could not move

## Notes
- Project: `lanes/pcb/bms/` (design/intent.md, parts/, datasheets/, decisions.md). Size proof: `lanes/pcb/bms-area.md`. Skills: `lanes/pcb/skills/` (pcb-design, pcb-review), linked into `~/.claude/skills/`. kicad-happy v3.0.2 is the second reviewer.
- DigiKey API key at `~/.config/pcb-secrets/digikey.env` (mode 600, outside the repo). API stock numbers stay out of the repo (DigiKey terms).
- Key decisions (Chris, 2026-11-27):
  - board 95 × 55 mm (superseded 2026-11-29 by 140 × 65, B14);
  - one connector per destination J1–J10;
  - precharge by 2 series P-FETs, same orientation;
  - firmware self-test instead of per-output LEDs;
  - USB-C for flashing;
  - zero-holding-current inverter remote (latching relay);
  - BMS fab PCBWay, or possibly NextPCB;
  - HVC rev 1.0 is the schematic style reference.
