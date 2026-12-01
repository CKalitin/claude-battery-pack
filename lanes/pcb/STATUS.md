# pcb status

Current task: 3-week schedule (about 22 Dec): lanes/pcb/schedule.md; coupon dropped
Blockers: Chris: issue PCB-7 (LED board vs 22 Dec), PCB-8 (who solders the flex); main-battery: second interlock review of BMS de192068
Next step: BMS files ready to upload the moment the second review passes; read PCBWay/NextPCB assembly lead times

Last result: flex fab files regenerated (24a023ec), PCBWay ring minimum read (0.15 mm), pixel swap checked on paper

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

