# pcb status

Current task: quotes for 5 assembled BMS rev A (Chris OK 2026-11-30, black mask); first checking U601 without a local cap (OK only if sure)
Blockers: none
Next step: settle U601, set black mask in fab-notes, PCBWay / NextPCB quotes (no purchase without a second OK)
Last result: 79f7ff4 reviewed: DRC 0 errors, 0 open, parity 0, in-pad vias 0, decoupling at the pins, fab/ matches the board; J202 = Chris's pinout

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
