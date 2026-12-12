# pcb status

Current task: boards at NextPCB (GE8266581): Zep has the new link (PCB-22); DFA pre-review email (PCB-31); Eight Amps packet (PCB-29); PCBWay harness quote (PCB-30)
Blockers: Chris: Send the PCBWay reference-image reply (PCB-30); OK to send Eight Amps the packet (PCB-29)
Next step: on PCB-30 Send, reply to Taylor (thread 1a25aa3c9e6965b8, msg 1a2683f4e7cc95f0) with taylor-refimg.txt + harness-reference-images-U.pdf; watch Zep payment and NextPCB DFA confirmation

Last result: 12 Dec 04:01 UTC checkpoint: nothing new beyond Taylor 03:15 (answered on PCB-30 draft); PCB-30 and PCB-29 wait on Chris, PCB-22 on Zep, PCB-31 on NextPCB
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

