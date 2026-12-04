# pcb status

Current task: FRONT-PANEL STOP (Chris via ops): LED-side facts + option A (pixel row under the charge pipe) for main-battery by 22:30 UTC (helper pcb-frontpanel-led); PCB-22 LED order held. BMS rev C1 upload running (helper pcb-PCB-23-upload)
Blockers: none
Next step: after review PASS, helper uploads rev C1 to NextPCB (5 boards / 2 assembled, DNP list), reask PCB-23 with cart + total; 01:00 UTC report to ops

Last result: 20:33 UTC: rev C1 assembler files drop 13 hand-fit parts (041ec6d7, PASS); Chris chose A (5 W LED cap until bench); fw README updated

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

