# pcb status

Current task: helper pcb-PCB-7-nextpcb re-uploading checked BMS/LED (2 assembled) + flex to NextPCB (cart only, due ~22:00 UTC); waiting on PCBWay audit T-1P18 + Liam
Blockers: none (main-battery: rear-mount inlet 6100-3 option, then its issue for Chris on who solders mains)
Next step: check NextPCB helper result, post in PCB-7; re-cut C15/C17 if Chris picks the rear-mount inlet

Last result: 21:25 UTC: cables rev P (9d99017): C15 L/N 320 from v17-lid4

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

