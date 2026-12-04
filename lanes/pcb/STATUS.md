# pcb status

Current task: PCB-23 BMS C1+IMON in NextPCB cart (P-ASA16/T-AA11/B-AA11, ~$490), Chris final yes pending; LED REV C 617 px re-spin (helper pcb-led-617, ~3 pt budget)
Blockers: Chris: final yes on PCB-23 (BMS order, ≤50 % lit LEDs); NextPCB: price B-AA11; Zep: sponsorship
Next step: when NextPCB prices B-AA11 → ping Chris + Zep update card; LED 617 review → upload; flex payable

Last result: 22:55 UTC: no vendor mail; LED 617 helper routing (2 +5V items near rods to clear)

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

