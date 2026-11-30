# pcb status

Current task: applying layout review pass 4 (L1-L5 and minors) on a copy; local reroute running
Blockers: none
Next step: cleanup and gates on the edited copy, new md5 to main-battery, short interlock re-check, then fab and quotes
Last result: schematic for pass 4 done (7 series resistors, GV14_EN between open pins, R1311 1.8 M): netlist match, ERC 0 errors; board file still md5 24a82849 until the edits are clean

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
