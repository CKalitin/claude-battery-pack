# pcb status

Current task: none active
Blockers: cell-stack measurement (MB-52) for the flex; NextPCB shipping of LED and flex, est. 28 Dec (PCB-22); BMS from PCBWay about 8 Jan
Next step: follow LED and flex shipping (est. 28 Dec, PCB-22); recheck the flex when MB-52 is measured; add the lid antenna to bringup step 24 when it is in the CAD

Last result: 24 Dec: SZNUD3124LT1G approved for Q1101/Q1102 only (fresh review), added to the DigiKey list for MB-28; cables handed to harness
Idle-ok: waiting on Chris (MB-52) and vendors (PCB-22)
## Vendor waits (no issue)
- JLCPCB Brand Advocate reply (applied 1 Dec, ex PCB-14).
- Canadian Circuits and Bittele sponsor replies (ex PCB-21, 4 Dec).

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

