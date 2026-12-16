# pcb status

Current task: PCB-22: LED assembly on hold at NextPCB (DFA pin-1 question); BMS priced at PCBWay $371.50 (≈ $171.50 after Liam)
Blockers: Chris: say Send NextPCB (LED pin-1 DFA reply; order on hold) and Send Liam (BMS order numbers), drafts on PCB-22
Next step: on Send NextPCB: reply to DFA msg 1a27ce50296b6fa6 to Gretchen cc linyilei with gretchen7.txt; on Send Liam: liam20.txt reply in thread 1a215767411a1e6a; then Chris pays BMS after Liam says how $200 applies

Last result: 16 Dec ~04:00 UTC: Taylor BMS quote $371.50 (61/61 lines, 22-25 days); NextPCB DFA EQ1-1 pin-1 answer reviewed (PASS, LED20 no dot); both drafts on PCB-22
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

