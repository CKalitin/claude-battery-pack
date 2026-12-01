# pcb status

Current task: BMS 066c80a9 at PCBWay for review (W703793AS1P9 / T-1P10W703793A); flex and LED decisions with Chris
Blockers: Chris: issue PCB-7 (which LED), PCB-9 (fuse the flex taps); PCBWay: BMS file review 1-2 days
Next step: read PCBWay review, parts price and assembly time; then draw the PCB-9 choice and LED BOM swap once answered

Last result: BQ link watchdog in firmware (92 host checks, ESP build from the current sources); BMS still under PCBWay review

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

