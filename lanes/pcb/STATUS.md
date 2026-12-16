# pcb status

Current task: PCB-30 harness route report posted (B: 2 vendor sets on new sheets ~$890); PCB-22 boards in production
Blockers: Chris: pick harness route on PCB-30 (B recommended); NextPCB: LED EQ release
Next step: on B or D: cable sheet rev (WAGO C16, maker crimp values, TEWA NTC on J9) then 2-set quotes from NextPCB and PCBWay; watch NextPCB EQ and shipping

Last result: 16 Dec ~15:00 UTC: harness route report (lanes/pcb/reports/harness-route.pdf) on PCB-30: A $2,163, B ~$888-1,138, D ~$633-763, C ~$277-302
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

