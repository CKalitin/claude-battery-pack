# pcb status

Current task: waiting: Zep (flex neck/tip in writing; flex auto-verified 21:31, not paid), PCBWay audit T-1P18 + Liam, NextPCB BMS hand-priced parts, main-battery post-merge lid lengths
Blockers: none (all outside parties; tracked in issues)
Next step: post Zep/PCBWay/NextPCB replies in their issues

Last result: 22:55 UTC: cables rev R (cb494c6), lid lengths confirmed from v17-lid5; inlet 3-144-633 x1 in Chris's DigiKey cart (his ask, not ordered)
Idle-ok: waiting on vendor replies (Zep, PCBWay/Liam, NextPCB)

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

