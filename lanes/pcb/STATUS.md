# pcb status

Current task: orders: LED REV C payable ($392.23, PCB-22: Zep update for OK); BMS C1+IMON (PCB-23: final yes + NextPCB parts price); flex ASA14 payable
Blockers: Chris: PCB-22 (Zep update / pay LED REV C); NextPCB: price BMS parts B-AA11
Next step: when NextPCB prices B-AA11 → ping Chris + Zep update card; LED 617 review → upload; flex payable

Last result: 00:21 UTC: Chris chose A on PCB-23 (617 LEDs, current-budget cap, BMS C1+IMON); RGB confirmed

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

