# pcb status

Current task: waiting on vendor replies (Zep flex neck/tip, PCBWay audit T-1P18 + Liam, NextPCB BMS hand-priced parts)
Blockers: none (all outside parties; tracked in issues)
Next step: post vendor replies in PCB-7 / PCB-18 / PCB-19

Idle-ok: waiting on vendor replies (Zep, PCBWay/Liam, NextPCB)
Last result: 01:25 UTC: PCB-16 hero renders (lanes/pcb/renders/hero, 4b085b7) + value-adding chart posted; ops has paths for Chris's blog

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

