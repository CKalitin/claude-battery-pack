# pcb status

Current task: fab plan PCBWay (BMS, LED) + NextPCB (flex), waiting on Zep
Blockers: Chris: issue PCB-7 (send the Liam follow-up); Zep (NextPCB) reply; main-battery: D53 run; MB-13 fan choice (Chris)
Next step: on Chris's Send: reply to Liam; after Zep: flex order for Chris to pay; LED no-hole after main-battery clean run and MB-13 fan

Last result: NextPCB BMS per-part leads read (14-27 wd with swaps, 11-16 hand-fit case); JLC form submitted; Liam follow-up in PCB-7 card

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

