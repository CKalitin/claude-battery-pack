# pcb status

Current task: BMS rev B waits for the autoroute OK; router-free prep done
Blockers: Chris: OK to restart the BMS rev B autoroute? (the system stopped it for low memory and said not to restart unasked; ops has it on your morning list). PCBWay Agree can wait for rev B
Next step: on Chris's OK, route the remaining 286 connections, then gates, independent review (design/gates/revB-review-brief.md), fab, re-quote
Last result: rev B silk 203 of 203, TH1301 at the cool top edge, stale pin numbers fixed in schematic notes and part docs (netlist match, ERC 0 errors), review brief written; DRC 0 errors, 286 unconnected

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
