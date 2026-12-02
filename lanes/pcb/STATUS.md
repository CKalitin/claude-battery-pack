# pcb status

Current task: NextPCB chosen for all three (Chris); waiting on his OK to send Zep the note; PCBWay BMS review for a speed comparison; checked 18:55 UTC
Blockers: Chris: PCB-7, send Zep the short upload note?; PCBWay: BMS review
Next step: send Zep the note on his tap; compare BMS dates when PCBWay's review lands

Last result: fw e209c78: Wi-Fi /status /log /selftest + lid button, 167 host checks pass (re-run by me), builds; button meaning conflict across docs noted for bring-up; not run on hardware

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

