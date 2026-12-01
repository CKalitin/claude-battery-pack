# pcb status

Current task: final quotes for the main order (flex with necks, LED at JLCPCB, BMS at PCBWay)
Blockers: Chris: issue PCB-7 (dimmer pixel yes or no), PCB-11 (how J1 is fitted), PCB-9 (chip fuses on the flex); PCBWay: BMS file review 1-2 days
Next step: JLC LED quote, 2 boards, both sides with F1 and J1 fitted; upload both boards to NextPCB for Zep; NextPCB flex quote; LED pixel rotation; read PCBWay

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

