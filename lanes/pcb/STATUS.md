# pcb status

Current task: PCB-25 scope widened (ops): maker layout rows for BMS Q*/J*/F* before BMS payment (sonnet gathers sources, then opus judges); PCB-22 Zep email card waits on Chris
Blockers: Chris: PCB-22 (send Zep the numbers + review nudge?), NextPCB sign-in; NextPCB: review BMS + flex
Next step: opus judges QJF rows -> release_check step L PASS on BMS; then BMS payment card

Last result: 04:42 UTC: release_check step L widened to U/Q/J/F on BMS (FAIL 14 until rows added, by design); PCB-22 reasked with Zep nudge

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

