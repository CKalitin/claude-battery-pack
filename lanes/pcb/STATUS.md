# pcb status

Current task: BMS rev B: hand copper, In2 split, buses and silk rule done; routing of the remaining nets waits on the autoroute OK
Blockers: Chris: OK to restart the BMS rev B autoroute? (the system stopped it for low memory and said not to restart unasked; ops has it on your morning list). PCBWay Agree can wait for rev B
Next step: route the remaining nets (Freerouting restart waits for Chris: a low-memory stop is not mine to override), then silk, gates, review, fab, re-quote; rev A on hold
Last result: rev B baseline autoroute did finish before the stop (6 unrouted, 26 clearance violations, no hand copper yet); rev A = tag bms-revA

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
