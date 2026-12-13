# pcb status

Current task: NextPCB boards GE8266581 (Zep to pay, PCB-22; DFA pre-review, PCB-31); PCBWay harness quote (PCB-30, reference images sent); Eight Amps packet (PCB-29)
Blockers: Chris: OK the follow-up email to Zep (PCB-22); OK to send Eight Amps the packet (PCB-29)
Next step: Mon 14 Dec ~00:30 UTC: re-test the GE8266581 link (chk.py) before Zep's day; PCBWay quote (Taylor, Mon); then the next sheet rev

Last result: 13 Dec ~15:30 UTC: Zep follow-up draft (zep13.txt) reviewed (PASS, fixes applied) and put on PCB-22 for Chris; recommend Send Monday ~01:00 UTC after the link re-test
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

