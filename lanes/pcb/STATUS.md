# pcb status

Current task: Chris 2026-11-30: overnight run at an extremely clean placement and routing (HVC as style reference), 0603 minimum; dimensions being agreed with main-battery
Blockers: none (PCBWay: ops says Chris signed in; check when the new fab files are ready)
Next step: study HVC, agree outline, block plan, aligned placement, route, checks, review, PCBWay quote
Last result: ESD diodes now TSD12C (button) and TSD05C (LED); MCU bootstrap parts moved for room; signal router running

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
