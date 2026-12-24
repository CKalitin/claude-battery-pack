# pcb status

Current task: second source for DMN61D8L-7 (SZNUD3124LT1G at Q1101/Q1102 only), with a fresh reviewer
Blockers: cell-stack measurement (MB-52) for the flex; NextPCB shipping of LED and flex, est. 28 Dec (PCB-22); BMS from PCBWay about 8 Jan
Next step: send the review result to main-battery for the DigiKey order (MB-28), then record it in charger-relay-driver.md, inverter-remote.md and sourcing/hand-fit-digikey.md

Last result: 24 Dec: cables, PCB-30 and cable mail handed to harness (PCB-38 closed, helper shut down); hand-solder parts list priced for MB-28
Idle-ok: waiting on the part review, Chris (MB-52) and vendors (PCB-22)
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

