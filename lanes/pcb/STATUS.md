# pcb status

Current task: BMS rev A layout rework (more layout time); J202 shunt pin map change done on the main board
Blockers: none
Next step: clear the 18 in-pad vias (on the committed board, incrementally, or via the r7 copy: 2 open, 18 in pads), then regenerate fab, fresh review (ordering NOT done)
Last result: J202 = Chris's harness map (B19, mating face confirmed), bms.kicad_pcb re-routed incrementally: DRC 0 errors, 0 open, parity 0, 1 accepted warning, in-pad vias 21 -> 18; fab/ regenerated. Not yet re-reviewed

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
