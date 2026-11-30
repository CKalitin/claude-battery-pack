# pcb status

Current task: clean re-placement on a 160 x 65 outline (agreed with main-battery): HVC studied, hand placement of all ~215 parts on a grid
Blockers: none (PCBWay: ops says Chris signed in; check when the new fab files are ready)
Next step: placement plan, route, checks, independent review, PCBWay quote
Last result: placement v2 (0 overlaps, decoupling gate 0, mask gate 0, 182 of 202 references on silk, boxed labels); Freerouting running with the signal bus pre-laid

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
