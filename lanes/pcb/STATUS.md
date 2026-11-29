# pcb status

Current task: BMS overnight pass: routing pass 4 (pass 3 timed out in the optimiser; adding pre-routed escapes for Q801 gate and U701 +5V)
Blockers: none
Next step: DRC to 0, silk pass, fab package, independent layout review (pcb-review-layout), fixes, final STATUS for Chris
Last result: pass 3 autorouter left 2 unroutable connections (Q801-4 gate 0.2 mm from a coil pad; 0.8 mm +5V into a TSSOP pin); schematic reviewed + fixed; main-battery v17 has the 140 x 65 board (0 clashes)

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
