# pcb status

Current task: harness (was pcb-harness) becoming a full agent (Chris, 24 Dec UTC): it finishes its handoff, ops starts the session, then I shut the helper down
Blockers: Chris on PCB-30 (send the two cable emails?); main-battery's later CAD run (C06, C09, C16, C13/C14); cell-stack measurement (MB-52) for the flex; NextPCB shipping of LED and flex, est. 28 Dec (PCB-22)
Next step: final harness handoff commit to ops; when its session is up: move PCB-30 to harness, narrow W-7 and W-8 to the boards, shut the helper down

Last result: 24 Dec: cables rev AB (e8d4f711), C05 released for quotation, C13/C14 blocked, buy list on hold; PCB-30 asked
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

