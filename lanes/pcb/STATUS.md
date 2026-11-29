# pcb status

Current task: BMS overnight pass (Chris 2026-11-29): finish schematic, then placement + routing to an orderable standard; connectors -> Mini-Fit Jr (Chris)
Blockers: main-battery: bigger BMS outline (~105x62 to 110x65) and +2 mm height for Mini-Fit Jr (13.8 mm mated)
Next step: integrate sheets 4-13 from teammates, schematic review, then placement/routing (pcb_build.py + Freerouting 2.6.0)
Last result: sheets 2 (Mini-Fit Jr now) and 3 verified; teammates on sheets 4-13 and custom footprints (pcb-bms-footprints)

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
