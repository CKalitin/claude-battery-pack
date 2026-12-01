# pcb status

Current task: request 17 (Chris: no flex PCB, derisk): fused rigid tap board + catalog FFC vs fuses on the BMS; BMS 9894ab56 also in interlock review
Blockers: main-battery: tap movement and FFC envelope; main-battery: interlock verdict on 9894ab56
Next step: lay out the tap board once geometry arrives; read the 15020 tip drawing

Last result: lanes/pcb/taps/design.md: rigid tap board + Vishay 0.5 A chip fuses + Molex gold FFC proposed, both sheets read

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

