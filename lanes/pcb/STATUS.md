# pcb status

Current task: lid cable re-cut to main-battery final layout v17-lid3 (helper pcb-cables-lid3-recut); PCB-16 renders from main-battery (~20 min)
Blockers: none (PCB-18 waits on PCBWay audit of T-1P18 + Liam; tracked in issue)
Next step: review lid re-cut; review main-battery PCB-16 renders with a fresh reviewer, post to PCB-16

Last result: 20:49 UTC: Liam emailed new BMS item W703793AS1P17 / T-1P18W703793A (Chris: "send it"); C04 rev M done; rev-d D8 updated for silver button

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

