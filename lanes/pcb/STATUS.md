# pcb status

Current task: waiting on Chris: PCB-22 (send NextPCB EQ2-1 approval, LED order on hold) and PCB-30 (which harness emails)
Blockers: Chris: OK the NextPCB approval reply on PCB-22 (LED order on hold) and pick harness emails on PCB-30; NextPCB: harness price
Next step: on Chris PCB-22 OK send pcb-work/tmp/nextpcb-eq2.txt in the EQ thread (1a28497a15ea5cd1) or EQ page; on PCB-30 answer send chosen emails; post NextPCB harness prices without C18

Last result: answered firmware: reset-time pin states (coil gates GPIO21/48 held off by DMN61D8L internal 100 k; PRE_PUMP high harmless, AC-coupled); no board change (inverter-remote.md, 9d811f20)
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

