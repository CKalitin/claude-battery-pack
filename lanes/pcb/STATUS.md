# pcb status

Current task: orders: LED REV C payable; BMS + flex under NextPCB review; PCB-22 Zep email waits on Chris
Blockers: Chris: PCB-22 (send Zep the numbers + review nudge?), NextPCB sign-in (CAPTCHA); NextPCB: review BMS + flex
Next step: read lanes/pcb/HANDOFF.md; recreate checkpoint cron; PCB-22 Zep email on Chris's answer; BMS payment card when B-AA11 priced; fresh review of flex §15 before flex payment
Idle-ok: waiting on Chris (PCB-22 Zep email, NextPCB sign-in) and NextPCB (BMS + flex review, BMS parts price); Mon Dec 7

Last result: 06:30 UTC Dec 7: maker rules: cables/maker-rules.md (13 PASS, 35 OPEN), flex §15 (7 PASS, 6 OPEN), flex tap screw settled with main-battery (ISO 7380 M3x5 bare, 0.6 N·m); no NextPCB mail, no Chris reply on PCB-22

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

