# pcb status

Current task: BMS rev B (215 x 65): placement v1 and MCU pin swap done; baseline autoroute stopped by the system for low memory (no result, not restarted)
Blockers: Chris: PCBWay asks you to click Agree on its export-control / content statement before files can be uploaded (tab is open on the host Chromium, form filled; or reply "agree" and I will click it). Then I upload and get the firm price
Next step: power copper + zones, hand buses, route, silk, gates, independent review, fab; then re-quote (rev A order path on hold)
Last result: rev B netlist matches, ERC 0 errors, crossings 115 -> 36; rev A kept as tag bms-revA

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
