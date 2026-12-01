# pcb status

Current task: fab plan PCBWay (BMS, LED) + NextPCB (flex), waiting on Zep
Blockers: Liam (PCBWay) and Zep (NextPCB) replies; main-battery: D53 run; Chris: MB-13 fan
Next step: on replies bring them to PCB-7; after Zep: flex order for Chris to pay; LED no-hole after clean run and fan

Last result: board renders redone black/orange (lanes/pcb/renders); Liam follow-up sent 1 Dec
Idle-ok: waiting on Liam and Zep replies, Chris (MB-13 fan) and main-battery D53 run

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

