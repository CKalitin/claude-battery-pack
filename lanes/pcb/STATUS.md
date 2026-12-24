# pcb status

Current task: none active; handover to harness waits on Chris (PCB-38)
Blockers: Chris on PCB-30 (send the two cable emails?); main-battery's new lengths for C06, C09, C13, C14, C16 (sockets were modelled wrong, inverter up 3 mm); cell-stack measurement (MB-52) for the flex; NextPCB shipping of LED and flex, est. 28 Dec (PCB-22)
Next step: when ops says harness is up: `issue owner PCB-30 harness`, narrow W-7 and W-8, shut the helper down, close PCB-38

Last result: 24 Dec: PCB-30 emails corrected (lengths not final); BMS tails cut to 0.7 mm in the hand-solder notes; C13 and C14 get two PN10-56R-D rings per stud (cables rev AD), routes and lengths pending from main-battery
Idle-ok: waiting on Chris (PCB-38, PCB-30, MB-52) and vendors (PCB-22)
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

