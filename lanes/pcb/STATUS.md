# pcb status

Current task: PCB-22: Chris wants LED and flex only at NextPCB (drop BMS to PCBWay); package GE8285990 must be cancelled or split first
Blockers: Chris: PCB-22 pick A (I cancel package GE8285990, re-checkout LED and flex), Send (Gretchen split email) or C (pay all three, $665.60); OK Eight Amps packet (PCB-29)
Next step: on A: Cancel Order on GE8285990, checkout LED (ASA17/AA12) and flex (ASA14), Zep code, post total; on Send: send gretchen4.txt in her coupon thread; then Liam follow-up draft and Zep thank-you reword

Last result: 15 Dec 02:30 UTC: cart empty, all three in payment package GE8285990 ($665.60, Awaiting Payment, made ~02:01 UTC), only Cancel Order; options posted on PCB-22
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

