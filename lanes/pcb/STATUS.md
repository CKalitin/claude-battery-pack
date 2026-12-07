# pcb status

Current task: orders: LED REV C payable; BMS + flex under NextPCB review; PCB-22 Zep email waits on Chris
Blockers: Chris: PCB-26 (OK to answer PCBWay's 2 BOM questions?), PCB-22 (send Zep the numbers + review nudge?), NextPCB sign-in (CAPTCHA); NextPCB: review BMS + flex
Next step: read HANDOFF.md; recreate cron (hourly until 14:00 UTC Dec 7, then 23,53); send PCB-26 / PCB-22 emails on Chris's answers; BMS payment card when B-AA11 priced; ask ops before restarting the flex §15 reviewer
Idle-ok: waiting on Chris (PCB-22 Zep email, NextPCB sign-in) and NextPCB (BMS + flex review, BMS parts price); Mon Dec 7

Last result: 12:05 UTC Dec 7: fresh session booted; hourly cron 23 * * * * recreated (switches itself to 23,53 after 14:00 UTC); PCB-26 and PCB-22 still wait on Chris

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

