# pcb status

Current task: BMS: fixing layout re-review (FIX THEN ORDER: B1 182 vias in SMD pads from Freerouting fanout, M1 C301-VIN link, 3 minors); re-route r5 running with fanout off
Blockers: none
Next step: finish/ripup/widen/trunk/silk, DRC 0 + via-in-pad 0, fab, quick re-check by the reviewer (ordering NOT done; needs Chris)
Last result: r4 routed + finished: DRC 0/0/0, parity 0; fab package built; main-battery confirmed the mechanics match v17 (4bded52)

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
