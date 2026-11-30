# pcb status

Current task: front LED board started (intent, LED part audit); flex priced at NextPCB 212 USD list and PCBWay 282 USD (5 bare, shipped)
Blockers: PCBWay: BMS file review 1-2 days
Next step: LED board header position with main-battery, then generator (outline, 309 pixels, chain, power pours). Fallback: LED firmware power-cap note
Last result: flex layout 446.5 x 87 mm DRC 0/0/0; Chris decisions B31 recorded (via ops)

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
