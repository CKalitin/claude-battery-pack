# pcb status

Current task: final quotes for the main order (flex with necks, LED at JLCPCB, BMS at PCBWay)
Blockers: Chris: issue PCB-7 (dimmer pixel: yes, no or wait for the grid); PCBWay: BMS file review
Next step: helpers running: pcb-PCB-11-pcbway (PCBWay LED quote, BMS review state), pcb-PCB-7-grid (LED grid alternative on a copy, lanes/pcb/led-grid); then one table for PCB-11

Last result: sim posted (PCB-7); NextPCB BMS 668.86 USD, 19-29 working days, so BMS to PCBWay by Chris rule; helpers running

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

