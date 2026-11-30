# pcb status

Current task: rev B autoroute queued/running through heavy-run (review pass 3 findings applied); doc fixes meanwhile
Blockers: none
Next step: finish routing passes, gates, independent layout review, fab, re-quote (tick PCBWay Agree)
Last result: schematic 170 parts / 65 unique / 9 connectors, ERC 0 errors; BQ-side gate buffers on REG2 (E1), USB hot plug 5.2 V max in ngspice (E2); prep copy DRC 0 errors, 237 open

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
