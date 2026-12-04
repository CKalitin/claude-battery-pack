# pcb status

Current task: LED REV C 617 px done + reviewed (c68bef1f); making J1/F1 hand-fit, then NextPCB upload (sonnet); BMS C1+IMON awaiting Chris yes + NextPCB parts price
Blockers: Chris: final yes on PCB-23 (BMS order, ≤50 % lit LEDs); NextPCB: price B-AA11; Zep: sponsorship
Next step: when NextPCB prices B-AA11 → ping Chris + Zep update card; LED 617 review → upload; flex payable

Last result: 23:26 UTC: LED REV C routed DRC 0/0, release PASS, review fixes done (current-budget cap, pin-1 remarks)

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

