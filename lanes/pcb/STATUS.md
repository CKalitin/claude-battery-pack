# pcb status

Current task: BMS overnight pass: routing pass 3 running (inner layers locked as planes, 0.2 mm default clearance); pass 2 reached 2 DRC errors / 2 unconnected
Blockers: none
Next step: DRC to 0, silk pass, fab package, independent layout review (pcb-review-layout), fixes, final STATUS for Chris
Last result: schematic reviewed + fixed; main-battery v17 has the 140 x 65 Mini-Fit board (0 clashes); fab notes in lanes/pcb/bms/hw/fab-notes.md

## Notes
- Project: `lanes/pcb/bms/` (design/intent.md, parts/, datasheets/, decisions.md). Size proof: `lanes/pcb/bms-area.md`. Skills: `lanes/pcb/skills/` (pcb-design, pcb-review), linked into `~/.claude/skills/`. kicad-happy v3.0.2 is the second reviewer.
- DigiKey API key at `~/.config/pcb-secrets/digikey.env` (mode 600, outside the repo). API stock numbers stay out of the repo (DigiKey terms).
- Key decisions (Chris, 2026-11-27):
  - board 95 × 55 mm final;
  - one connector per destination J1–J10;
  - precharge by 2 series P-FETs, same orientation;
  - firmware self-test instead of per-output LEDs;
  - USB-C for flashing;
  - zero-holding-current inverter remote (latching relay);
  - BMS fab PCBWay, or possibly NextPCB;
  - HVC rev 1.0 is the schematic style reference.
