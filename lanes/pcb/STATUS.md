# pcb status

Current task: LED pixel lead time at JLCPCB; flex with neck default + chip fallback (Chris); BMS at PCBWay for review
Blockers: PCBWay: BMS file review 1-2 days; main-battery: tab movement check after the neck flex is drawn
Next step: main-battery tab check on the neck draft; CUT mark; LED pixel swap on the board files and rotation check; read PCBWay

Last result: neck-default flex drawn (draft, DRC 0); JLCPCB LED quote 220.87 USD before shipping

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

