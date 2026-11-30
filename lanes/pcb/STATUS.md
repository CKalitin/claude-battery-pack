# pcb status

Current task: review 3 findings fixed on the board (8 decoupling caps at their pins, in-pad gate corrected); re-check running
Blockers: none
Next step: reviewer re-check; then ask Chris about ordering (NOT authorised yet)
Last result: bms.kicad_pcb DRC 0 errors, 0 open, parity 0, in-pad vias 0 (corrected gate); 2 warnings (accepted neck, silk on U701 pin-1 mark); fab/ regenerated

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
