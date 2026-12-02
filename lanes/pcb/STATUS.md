# pcb status

Current task: PCB-7: Chris reviews quotes in the morning (his words); question on the Liam reply open
Blockers: Chris: PCB-7, send Liam the two cart item numbers? (draft in the issue); PCBWay audit; Zep reply
Next step: send exactly the approved Liam draft when Chris answers; re-upload the flex at NextPCB when ordering

Last result: flex tail 3 live (4e3b16ca, Docan studs, riser +5.5), fab re-plotted; Liam may sponsor after review (PCB-7 question to Chris)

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

