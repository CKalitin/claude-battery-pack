# pcb status

Current task: BMS phase 3 schematic: framework + sheet 3 POWER done (netlist verified); teammates pcb-bms-sch-monitor (4,7,13), pcb-bms-sch-mcu (5,6,12), pcb-bms-sch-drivers (8-11) drawing in parallel; pcb drawing sheet 2 CONNECTORS + root
Blockers: none
Next step: integrate all sheets, full verify/ERC, render PDF to Chris, then independent pcb-review-schematic
Last result: generator lanes/pcb/bms/hw/gen/ (build.py: lint -> write -> KiCad netlist == spec -> ERC -> PDF); sheet 3 matches its spec exactly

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
