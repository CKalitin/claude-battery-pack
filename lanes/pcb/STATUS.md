# pcb status

Current task: LED board routing with the GND fuse and edge rules: data row turns and one 5 V join being closed
Blockers: none (PCBWay BMS file review is pending, parts price not in, but it stops no work)
Next step: finish LED route, checks, second review, fab files and NextPCB quote (no order). Fallback: read PCBWay BMS total
Last result: LED board drop 36 mV at 2 A; flex priced NextPCB 212, PCBWay 282 USD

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
