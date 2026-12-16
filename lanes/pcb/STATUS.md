# pcb status

Current task: PCB-30 harnesses: rev V sheets built (WAGO C16, C18 NTC, maker values); fresh review running; then NextPCB 1- and 2-set quote via tool
Blockers: Chris: Send both (Zep/Liam harness sponsorship asks, PCB-30); NextPCB: LED EQ release
Next step: cable sheet rev (WAGO C16, maker crimp values, PV1 solder, TEWA NTC J9) in make_sheets.py, then 2-set quotes; Chris share <= $500

Last result: 16 Dec: rev V quote zip lanes/pcb/cables/quote/harness-quote-V.zip (11 released cables, 15 checks pass), commit 4f361894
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

