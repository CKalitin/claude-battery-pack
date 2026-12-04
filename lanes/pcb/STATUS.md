# pcb status

Current task: DEADLINE 22:00 MST: BMS rev C1 respin (leaded buck; helper pcb-PCB-23-respin, re-upload ~03:00 UTC); NextPCB support re-quote + Zep sponsorship pending
Blockers: none
Next step: reask PCB-22/23 with the stock plan + Zep email (reviewed); flex when NextPCB clears review; 18:00 MST report to ops

Last result: 19:42 UTC: NextPCB support emailed (Chris: Decision A) with BOM answers/DNP/U301 question; Zep emailed order numbers; LMR604205 2 A fallback reviewed PASS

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

