# pcb status

Current task: waiting: PCBWay audit of BMS T-1P18 + Liam (PCB-18); main-battery to extend lid wire paths to joints for a final re-cut
Blockers: none (PCBWay/Liam on PCB-18; main-battery lid paths)
Next step: on PCBWay audit mail: post parts price in PCB-18; on main-battery paths: re-cut lid cables, drop ⚠️ gaps

Last result: 20:55 UTC: PCB-16 answered with LED + BMS mounting CAD views (reviewed); cables rev N (84a6f9f) cut from v17-lid3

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

