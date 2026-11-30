# pcb status

Current task: LED board: wired schematic done; routing job stopped by the system for low memory, search now bounded (not re-run)
Blockers: ops: go-ahead to restart the LED route (killed for low memory; main-battery CAD export is running); PCBWay: BMS file review 1-2 days
Next step: check LED routing result, sync check PCB vs schematic, then silk and review. Fallback: flex NTC assembly price
Last result: LED header position locked with main-battery (y -72.96); flex priced NextPCB 212, PCBWay 282 USD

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
