# pcb status

Current task: BMS quotes: NextPCB done (787.70 USD + shipping); PCBWay waits for Chris to agree to its statement; delta check running
Blockers: Chris: PCBWay asks you to click Agree on its export-control / content statement before files can be uploaded (tab is open on the host Chromium, form filled; or reply "agree" and I will click it). Then I upload and get the firm price
Next step: NextPCB firm quote now; PCBWay upload after Chris agrees
Last result: clean BMS layout reviewed ORDER (0 blockers, 0 majors); NextPCB total 787.70 USD + shipping for 5 assembled, 77/77 parts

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
