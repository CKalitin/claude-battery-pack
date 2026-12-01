# pcb status

Current task: firmware self-test (night plan, ops): host tests for the brown-out counter and ADC range, LED timing against SK6805
Blockers: Chris: issues PCB-7 (22 Dec at JLCPCB, or Next/Way in January, or wait to 3 Dec) and PCB-14 (submit the JLC form); Zep reply; PCBWay BMS audit
Next step: wait: LED without air holes (MB-13, Chris 2026-12-01) after main-battery D53 clean run and his fan choice; JLC cart helper; U301 swap on a copy if he picks JLCPCB

Last result: Next/Way timelines and JLC form draft posted; no Zep reply at 16:25 UTC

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

