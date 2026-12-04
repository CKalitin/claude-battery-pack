# pcb status

Current task: LED board REV C, 618 pixels (Chris MB-34 "I want all 600 LEDs"; cost confirm pending), helper pcb-led-618, routing target 12:00 UTC Dec 5; BMS rev C1 in NextPCB review
Blockers: none
Next step: when NextPCB prices B-AA10, reask PCB-23 to pay + Zep update card; 01:00 UTC report to ops; antenna line once main-battery gives the length

Last result: 21:10 UTC: 618-px plan to main-battery (3.1 W idle, ~4 % white at 5 W, 4 layers, Dec 6-7); one data chain, no BMS change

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

