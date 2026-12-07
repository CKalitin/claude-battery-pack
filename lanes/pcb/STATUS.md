# pcb status

Current task: orders: LED REV C payable; BMS + flex under NextPCB review; PCB-22 Zep email waits on Chris
Blockers: Chris: PCB-27 (thicker gold on flex fingers?), PCB-26 (OK to answer PCBWay?), PCB-22 (send Zep email?), NextPCB sign-in (CAPTCHA); NextPCB: review BMS + flex
Next step: reask PCB-22 with reviewed zep6.txt (order numbers and BOM answers); act on PCB-27/26 answers; NCU18 land row via Chrome
Idle-ok: waiting on Chris (PCB-22 Zep email, NextPCB sign-in) and NextPCB (BMS + flex review, BMS parts price); Mon Dec 7

Last result: 16:10 UTC Dec 7: NextPCB quote PI GE8218158 USD 952.81 (LED and BMS) posted on PCB-23; BMS parts priced 107.72; new Zep draft (BOM answers) under fresh review for PCB-22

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

