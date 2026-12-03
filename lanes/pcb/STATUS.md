# pcb status

Current task: PCB-19 cart review running; BMS needs NextPCB's own review (DFM) before it goes back to Chris; PCB-16 renders reviewed and posted
Blockers: Liam: PCBWay BMS sponsorship; review agent: PCB-19
Next step: on Chris's word, draft the Liam ask; watch PCBWay's rev C BMS quote

Last result: NextPCB BMS ASA10 554.39 + 4 hand lines, LED ASA11 292.67, 14-27 wd, 2 assembled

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

