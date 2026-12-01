# pcb status

Current task: firmware self-test (night plan, ops): host tests for the brown-out counter and ADC range, LED timing against SK6805
Blockers: Chris: issues PCB-7 (22 Dec at JLCPCB, or Next/Way in January, or wait to 3 Dec) and PCB-14 (submit the JLC form); Zep reply; PCBWay BMS audit
Next step: helper pcb-PCB-7-nextleads (NextPCB per-part lead times and stocked swaps); then PCB-7 answer, MB-13 fan, LED no-hole

Last result: JLCPCB cart read: 759.44 USD for BMS+LED+flex, 812.61 with UPS after coupon (stale LED and BMS parts, do not order); rotation table in bms fab-notes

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

