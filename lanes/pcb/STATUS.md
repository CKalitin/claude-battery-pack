# pcb status

Current task: layout review 3: ORDER for 0f1d8f7; delta check of 268b5e4 (2 more caps moved) running
Blockers: none
Next step: reviewer re-check; then ask Chris about ordering (NOT authorised yet)
Last result: review 3: 0 blockers, 0 majors, 4 minors (2 fixed in 268b5e4; U302 and U601 caps for Chris to accept). Board: DRC 0 errors, 0 open, parity 0, in-pad vias 0; fab/ current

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
