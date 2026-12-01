# pcb status

Current task: LED board: empty copper strips joined (83 bridges, all 2.2 mm or less), gates pass; second review running
Blockers: none (PCBWay BMS file review is pending, parts price not in, but it stops no work)
Next step: act on review 2, then NextPCB quote (no order). Fallback: PCBWay BMS total
Last result: LED board render sent; 5 V drop 33 mV at 2 A, bridges 64 -> 83 but longest 17.6 -> 2.2 mm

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
