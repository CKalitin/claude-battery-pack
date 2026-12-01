# pcb status

Current task: firmware self-test (night plan, ops): host tests for the brown-out counter and ADC range, LED timing against SK6805
Blockers: Chris: issue PCB-7 (BMS route: JLCPCB, wait for Zep, or January); Zep (NextPCB) reply; PCBWay: BMS assembly audit
Next step: act on the PCB-7 answer: prepare the chosen cart (no order), draft replies for Chris

Last result: BMS options carded in PCB-7 (14:55 UTC); no Zep reply at 15:25 UTC
Idle-ok: waiting on Chris for PCB-7 and on Zep/Liam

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

