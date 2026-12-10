# pcb status

Current task: NextPCB orders (flex re-review PCB-27, then Zep Pay-by-Other PCB-22); Eight Amps packet waits for Chris (PCB-29)
Blockers: Chris: OK to send Luke (Eight Amps) the quote packet (PCB-29); NextPCB: flex re-review (PCB-27)
Next step: recheck flex ASA14 at 00:00 and 00:30 UTC; if not cleared by ~01:00 UTC, post a support follow-up draft on PCB-27 for Chris; act on PCB-29 if he answers
Idle-ok: waiting on NextPCB flex re-review (PCB-27) and Chris (PCB-29)

Last result: 10 Dec 00:30 UTC: flex ASA14 still Under Review; support follow-up drafted (pcb-work/tmp/nextpcb-flex-followup.txt), goes on PCB-27 at 01:00 if still pending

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

