# pcb status

Current task: DEADLINE 22:00 MST: BMS rev C1 in NextPCB review (P-ASA15/T-AA10/B-AA10, $488.21); LED PCB-22 held for the front-panel decision (main-battery issue); flex payable
Blockers: none
Next step: when NextPCB prices B-AA10, reask PCB-23 to pay + Zep update card; 01:00 UTC report to ops; antenna line once main-battery gives the length

Last result: 20:55 UTC: rev C1 uploaded (cb5fab91); front-panel LED facts to main-battery (c9d7d03f); antenna DigiKey draft (d333f1d1)

## Notes
- Firmware is owned by the firmware agent since 2026-12-03 (lanes/firmware/fw); pcb answers its hardware questions and reviews its safety logic.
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

