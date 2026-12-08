# pcb status

Current task: PCB-22: cancel every old revision at NextPCB and PCBWay (Chris, 8 Dec); keep LED ASA17/AA12, BMS ASA16/AA11, flex ASA14
Blockers: Chris: one click in the NextPCB Google sign-in popup on host Chromium (popups are out of my reach), then I cancel the old NextPCB revisions (PCB-22)
Next step: budget mode to Wed 10 Dec 17:00 UTC (ops): mail check only per checkpoint; act on Chris's PCB-22 answer if he gives one
Idle-ok: waiting on Chris (PCB-22 Pay-by-Other plan, stray order GE8236403), NextPCB flex ASA14 review; 8 Dec

Last result: 8 Dec 17:37 UTC: PCBWay cart emptied of all 7 old groups (PCB-22, Chris's order); NextPCB signed out

## Notes
- Firmware is owned by the firmware agent since 2026-12-03 (lanes/firmware/fw); pcb answers its hardware questions and reviews its safety logic.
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

