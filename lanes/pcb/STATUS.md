# pcb status

Current task: PCB-16: fixing jagged connector shading in hero renders (helper pcb-PCB-16-hero2), then fresh review + re-post; vendor replies pending (Zep, PCBWay/Liam, NextPCB); D58 earth re-cut after main-battery confirms
Blockers: heavy-run slots held by main-battery full_run.sh (--alone) since 02:57 UTC; PCB-16 re-renders queue behind it (ops asked)
Next step: review new renders and crops with a fresh reviewer, post in PCB-16, send paths to ops

Last result: 03:45 UTC: render artifact narrowed: not normals/coplanar faces, not SSAO; raytrace reflections next test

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

