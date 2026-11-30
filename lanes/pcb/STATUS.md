# pcb status

Current task: BMS rev A layout finished and independently reviewed (ORDER, 0 blockers, 0 majors)
Blockers: Chris: BMS rev A is ready to order (5 assembled). Need: go-ahead to get a PCBWay (or NextPCB) quote, mask colour (default green), and OK to leave the USB protection chip without a local cap
Next step: on Chris's OK, quote (no purchase without a second explicit OK)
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
