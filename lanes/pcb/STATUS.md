# pcb status

Current task: orders: LED REV C payable; BMS + flex under NextPCB review (cart unreadable until Chris signs in to NextPCB)
Blockers: NextPCB: review BMS ASA16/AA11/B-AA11 + flex ASA14
Next step: B-AA11 price → Zep email card (PCB-22); re-read cart once Chris signs in to NextPCB

Last result: 04:15 UTC: PCB-25 per-IC datasheet layout audit: 0 blocker/major, 4 minors → rev D D9-D12; nothing changes the orders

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

