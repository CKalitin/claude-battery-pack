# pcb status

Current task: BMS rev A layout rework (Chris 2026-11-29: more layout time): scripted plane vias / fan-out and placement room so no via lands in an SMD pad
Blockers: none
Next step: classify the in-pad vias, script GND/+BATT pad vias and fine-pitch escapes, add placement room in the dense clusters, re-route, viapad 0 (ordering NOT done)
Last result: fanout.py: every GND/+BATT SMD pad (139) gets its own via beside the pad before routing, DRC clean, 0 in pads (the r4 in-pad vias were 110 plane + 87 signal + 15 power); routing pass r7 running with it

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
