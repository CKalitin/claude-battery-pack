# pcb status

Current task: waiting on vendor replies (Zep flex neck/tip, PCBWay audit T-1P18 + Liam, NextPCB BMS hand-priced parts); D58 earth re-cut after main-battery confirms
Blockers: none
Next step: post vendor replies in PCB-7 / PCB-18 / PCB-19; re-cut C17/H2b when main-battery confirms D58

Idle-ok: overnight, required work done (Chris 2026-12-03)
Last result: 04:25 UTC: Liam acked T-1P18 (waits on PCBWay review); PCB-16 renders v3 delivered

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

