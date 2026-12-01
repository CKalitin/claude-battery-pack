# pcb status

Current task: final quotes for the main order (flex with necks, LED at JLCPCB, BMS at PCBWay)
Blockers: Chris: issue PCB-9 (which fuses are fitted on the flex); PCBWay: BMS file review 1-2 days
Next step: upload LED (SK6805 BOM) and BMS (066c80a9) to NextPCB for quotes (Zep agreed to sponsor PCBA for both, 30 Nov); JLC 2-board LED quote with J1 F1 fitted; NextPCB flex quote; LED pixel rotation

Last result: Zep sponsors PCBA for both boards (email 30 Nov); JLC LED 220.87 for 5; flex bare 75.53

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

