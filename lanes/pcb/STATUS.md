# pcb status

Current task: PCB-7: Chris to choose supplier now that NextPCB dates are in; checked 10:55 UTC
Blockers: Chris: PCB-7, which way for the three boards (NextPCB dates: BMS ships 29 Dec-13 Jan)
Next step: send exactly the approved Liam draft when Chris answers; re-upload the flex at NextPCB when ordering

Last result: NextPCB current items in cart: BMS 690.97, LED 503.68, flex 201.81; dates read

## Notes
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

