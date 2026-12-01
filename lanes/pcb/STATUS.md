# pcb status

Current task: none; at 22:55 UTC no new vendor mail, waiting on quotes and replies (PCB-7)
Blockers: PCBWay: audit of the rev C and REV B items; Liam and Zep: replies; NextPCB: flex tip 0.30 mm and neck widths unconfirmed (no one has asked them beyond the order note)
Next step: read PCBWay's audit result (1-2 days), Liam and Zep replies, then bring the order choice to Chris

Last result: NextPCB verified the new flex files 22:01 UTC (not paid); cart quotes BMS 277.94, LED 618.68 (parts excluded), flex 207.71; nothing ordered
Idle-ok: PCBWay audit (1-2 days), Liam and Zep replies, Chris on MB-16 (main-battery); no order allowed, until replies arrive (checked each checkpoint)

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

