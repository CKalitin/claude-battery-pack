# pcb status

Current task: NextPCB orders payable: flex gold → ENIG 3 µin when Edit Order unlocks (PCB-27); Zep sponsorship codes (PCB-22)
Blockers: Chris: cancel stray NextPCB order GE8236403 (old LED) and OK the Zep "Pay by Other" plan (PCB-22); NextPCB: flex ASA14 review; PCBWay: T-1P18 quote
Next step: on Chris's A (PCB-22): cancel GE8236403, check out LED+BMS, Pay By Others, send zep10 with the link; cart check for flex ASA14 at each checkpoint
Idle-ok: waiting on Chris (PCB-22 Pay-by-Other plan, stray order GE8236403), NextPCB flex ASA14 review, PCBWay T-1P18 quote; 8 Dec

Last result: 8 Dec 09:30 UTC: Zep replied (wants one "Pay by Other" link for the final orders); stray order GE8236403 holds the OLD LED group, Chris warned on PCB-22; zep10 draft with reviewer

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

