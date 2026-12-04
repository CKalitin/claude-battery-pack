# pcb status

Current task: PCB-16: polished hero renders of BMS/LED/flex (helper pcb-PCB-16-hero) + value-adding time breakdown (reviewed, cd473f5) for Chris's blog
Blockers: none (all outside parties; tracked in issues)
Next step: check the renders, post renders + chart in PCB-16, send paths to ops; vendor replies (Zep, PCBWay/Liam, NextPCB) still open

Last result: 00:55 UTC: value-adding breakdown reviewed: BMS 1.5 %, LED 1.2 %, flex 2.4 % (lanes/pcb/blog/)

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

