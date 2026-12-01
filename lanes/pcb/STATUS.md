# pcb status

Current task: flex tail redesign for the 80 mm fan (Chris); fab replies
Blockers: Liam (PCBWay) and Zep (NextPCB) replies; main-battery: D53 run; Chris: MB-13 fan
Next step: helper pcb-MB-13-flex designs the flex tail around the fan; replies from Liam and Zep; LED no-hole after main-battery clean run

Last result: board renders redone black/orange (lanes/pcb/renders); Liam follow-up sent 1 Dec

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

