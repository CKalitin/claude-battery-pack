# pcb status

Current task: BMS islands done (52 ground vias, board 38a41502, all checks pass); LED board draft 3 passes all gates
Blockers: none (PCBWay BMS file review is pending, parts price not in, but it stops no work)
Next step: PCBWay file re-upload before any order; NextPCB LED quote (no order). Fallback: PCBWay BMS total
Last result: BMS copper islands filled, fab files regenerated; LED board 0 open, strict edge gate passes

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
