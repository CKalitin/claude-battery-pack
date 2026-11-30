# pcb status

Current task: flex electrical design draft 1 (lanes/pcb/flex/design.md); interfaces to main-battery for locking
Blockers: main-battery: flex inputs (tap node order, NTC sites, spine side); PCBWay: file review 1-2 days
Next step: Fallback: bring-up plan for rev B, then firmware self-test spec; read PCBWay's total when reviewed (no checkout)
Last result: PCBWay W703793AS1P5 submitted for review, nothing paid; NextPCB 678.19 USD + shipping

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
