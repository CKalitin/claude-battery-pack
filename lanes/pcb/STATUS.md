# pcb status

Current task: BMS overnight pass: schematic assembled (217 parts, 142 nets, netlist == spec, ERC 0 errors); first placement (130 x 65 mm, 51 %) and Freerouting passes running
Blockers: none (main-battery agreed: board lowered 2 mm, envelope x -105...+80, y -20...+45)
Next step: route to 0 unconnected / 0 DRC errors, BOM stock check, fab outputs, independent schematic + layout reviews
Last result: pcb_build.py (netlist -> board, placer) + route.py (planes, Freerouting 2.6.0, DRC); pass 1 routed all but 1 connection

## Notes
- Project: `lanes/pcb/bms/` (design/intent.md, parts/, datasheets/, decisions.md). Size proof: `lanes/pcb/bms-area.md`. Skills: `lanes/pcb/skills/` (pcb-design, pcb-review), linked into `~/.claude/skills/`. kicad-happy v3.0.2 is the second reviewer.
- DigiKey API key at `~/.config/pcb-secrets/digikey.env` (mode 600, outside the repo). API stock numbers stay out of the repo (DigiKey terms).
- Key decisions (Chris, 2026-11-27):
  - board 95 × 55 mm final;
  - one connector per destination J1–J10;
  - precharge by 2 series P-FETs, same orientation;
  - firmware self-test instead of per-output LEDs;
  - USB-C for flashing;
  - zero-holding-current inverter remote (latching relay);
  - BMS fab PCBWay, or possibly NextPCB;
  - HVC rev 1.0 is the schematic style reference.
