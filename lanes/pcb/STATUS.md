# pcb status

Current task: NextPCB orders payable: flex gold → ENIG 3 µin when Edit Order unlocks (PCB-27); Zep sponsorship codes (PCB-22)
Blockers: Chris: OK to send Zep the follow-up asking for LED and BMS sponsorship codes (PCB-26, draft in thread); NextPCB: flex ASA14 Edit Order (PCB-27); PCBWay: T-1P18 quote
Next step: vendor mail each checkpoint; re-read the NextPCB cart for ASA14 Edit Order about every 2 h in the Shenzhen working day (next ~09:25 UTC)
Idle-ok: waiting on Chris (send Zep nudge, PCB-26), NextPCB flex ASA14 Edit Order, PCBWay T-1P18 quote; 8 Dec

Last result: 8 Dec 07:27 UTC cart read: flex ASA14 still no Edit Order; old BMS AA8 group now also payable (superseded, do not pay); no new vendor mail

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

