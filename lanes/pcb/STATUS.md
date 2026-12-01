# pcb status

Current task: firmware self-test (night plan, ops): host tests for the brown-out counter and ADC range, LED timing against SK6805
Blockers: Zep (NextPCB) reply; PCBWay: BMS assembly audit; main-battery: cable lengths, diffuser window cut held
Next step: read the ESP32 build; 08:00 local (15:00 UTC): PCB-7 options as a question card

Last result: firmware host tests 112 checks 0 failures, 58 of 62 mutants caught, LED bit timing centred for SK6805; ESP32 build of the same code running (2026-12-01)
Idle-ok: PCB-7 card drafted (~/pcb-work/q7morning.md), posted 15:00 UTC 2026-12-01 so it does not ping Chris at night; Zep reply, main-battery lengths and PCBWay audit pending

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

