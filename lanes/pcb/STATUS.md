# pcb status

Current task: pass 4 edits routed on a copy (DRC 0 errors, 0 open); cleanup of the last via in pad running
Blockers: none
Next step: extra GND vias, stitching, silk, stack-up, gates, then new md5 to main-battery for the interlock re-check
Last result: connector and flex-tail audit (design/parts/connectors-revB-audit.md); pass 4 edits on a copy, Freerouting completion queued in heavy-run; board file still md5 24a82849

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
