# pcb status

Current task: REQUIRED tonight: (1) harness release C04/C07/C09/C16/C17 for 2nd quote (helper pcb-harness-release); (2) North American PCB sponsor survey + 3 drafts (helper pcb-na-sponsor-survey) → new issue by morning
Blockers: none
Next step: harness bundle path → main-battery (NextPCB + PCBWay quotes); NA survey → new issue with 3 drafts, tell ops

Last result: 05:25 UTC: harness release in fresh review (C03/H2b added, 19073-0132 splice ring); NA sponsor survey drafted, top-5 review running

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

