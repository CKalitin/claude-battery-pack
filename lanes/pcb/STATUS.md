# pcb status

Current task: pcb-harness (teammate) preparing the cable vendor and set-count question for PCB-30; main-battery's input passed on
Blockers: main-battery's CAD run (C06, C09, C16, C13/C14 lengths); cell-stack measurement by Chris (MB-52) for the flex fit; PCBWay's revised cable price (they quoted older drawings 18 Dec); NextPCB shipping of LED and flex, est. 28 Dec (PCB-22)
Next step: check pcb-harness's question when it reports; recheck the flex against new tap positions once the stack is measured

Last result: 24 Dec: flex fits as is if 8 bare cells total at least 290.7 mm, else move the busbar tap holes (flex/design.md, last section)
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

Idle-ok: waiting on vendors (PCB-30, PCB-22)
