# pcb status

Current task: night plan (ops): fab-ready sets, renders, firmware self-test; PCB-7 replies
Blockers: Liam (PCBWay), Zep (NextPCB): replies to 1 Dec emails; PCBWay: BMS assembly audit; main-battery: cable lengths
Next step: helper pcb-PCB-7-two saving LED to NextPCB cart with notes; then one independent review of the LED fuse change (pcb-review); firmware ADC and brown-out stubs

Last result: LED front SMD fuse live (2772da75), fab sets and renders done (lanes/pcb/renders), 2026-12-01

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

