# pcb status

Current task: NextPCB orders payable: Zep Pay-by-Other (PCB-22), flex gold when Edit Order unlocks (PCB-27)
Blockers: NextPCB support: reply to the flex gold email (PCB-27, sent 9 Dec)
Next step: watch for NextPCB support reply (Gmail thread 1a2587d04fc6bb7d); post new flex price on PCB-27, then the Zep package for all 3 on PCB-22
Idle-ok: waiting on NextPCB support (flex gold email, PCB-27); ops: usage 97 %, checkpoints read mail only, nothing new unless Chris asks, until Wed 10 Dec 17:00 UTC

Last result: 9 Dec 01:19 UTC NextPCB verified flex ASA14 at ENIG 1 µin, $180.06, no Edit Order; question on PCB-27; PCB-23 and PCB-26 closed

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

