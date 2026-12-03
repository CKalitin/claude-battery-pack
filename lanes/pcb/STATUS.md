# pcb status

Current task: lid cables: one re-cut once main-battery sends lengths for the inlet at (143, 6) and its PE flag direction; waiting on Chris (PCB-18, re-uploads); checked 18:25 UTC
Blockers: Chris: PCB-18, answer PCBWay and re-upload the checked BMS so Liam can decide on sponsoring it?
Next step: on Chris's go: re-upload BMS, LED, flex at NextPCB; answer firmware's hardware questions; review its safety spec

Last result: cables 758f091 (summary-vs-data text check; inlet tabs measured: PE 10.8 off the row, flags clear 3.6 mm+)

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

