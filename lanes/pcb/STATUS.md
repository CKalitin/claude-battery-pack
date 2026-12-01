# pcb status

Current task: request 17: flex kept, necks replaced by rated 0603 chip fuses (laid out, gates pass); BMS 9894ab56 in interlock review
Blockers: main-battery: interlock verdict on 9894ab56; bend radius (R 7) and tab compliance with the longer stiffener
Next step: apply the bend and compliance answers, regenerate flex fab files, re-price flex with 5 fuses

Last result: flex.kicad_pcb with FT1-FT5 chip fuses, DRC 0, flex/design.md §7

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

