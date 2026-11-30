# pcb status

Current task: Chris 2026-11-30: minimum 0603 passives. Converting every 0402, then re-place, re-route, re-check, re-quote
Blockers: none (for the later PCBWay quote Chris will need to sign in there: password + CAPTCHA)
Next step: 0603 parts in the schematic, then layout
Last result: delta review ORDER, 0 blockers, 0 majors; DRC 0 errors, 0 open, parity 0; PCBWay estimate 283 USD + parts (not firm)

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
