# pcb status

Current task: BMS rev A; waiting on main-battery review findings; PCBWay firm quote waits for Chris
Blockers: Chris: PCBWay asks you to click Agree on its export-control / content statement before files can be uploaded (tab is open on the host Chromium, form filled; or reply "agree" and I will click it). Then I upload and get the firm price
Next step: fix review findings together with the missing silk designators, regenerate fab + staged bundle, delta review; PCBWay upload after Chris agrees (stop before payment)
Last result: board bdf9dcf0 reviewed ORDER (21 parts lack silk designators, most fixable: earlier "by choice" corrected); 3D renders refreshed; PCBWay bundle staged in host ~/vm-outbox/pcbway-bms-revA; NextPCB 787.70 USD + shipping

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
