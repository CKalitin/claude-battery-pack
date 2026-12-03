# pcb status

Current task: flex T5 re-route for MB-17 at main-battery's check; PCB-7 waits on Zep and PCBWay; PCB-18 answers Chris's questions; checked 00:55 UTC 3 Dec
Blockers: Chris: PCB-18, send Zep the short update? (draft on the card); main-battery: flex T5 3D run; PCBWay: BMS review
Next step: make flex T5 live and re-plot after main-battery's clean run, re-upload the flex at NextPCB

Last result: note sent to Zep 2 Dec (Chris: "Decision: Send")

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

