# pcb status

Current task: PCB-22: LED and flex at NextPCB (GE8287098, $160.58) to pay; BMS to PCBWay with Liam ~$200
Blockers: Chris: pay NextPCB GE8287098 ($160.58, link valid to ~05:48 UTC 16 Dec); Send Liam (accept ~$200); then Send Zep; OK Eight Amps packet (PCB-29)
Next step: after payment: verify paid, close tab, zep20 on Send Zep; liam19 on Send Liam; when PCBWay prices BMS parts, post BMS total for Chris

Last result: 15 Dec 16:30 UTC: told Chris NextPCB is ready to pay via Gretchen email link; PCBWay BMS assembly still in audit; NextPCB and PCBWay sites signed out (ops told)
Idle-ok: waiting on Chris (PCB-22 payment, Send Liam/Zep; PCB-29) and PCBWay BMS audit (est. 16–17 Dec)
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

