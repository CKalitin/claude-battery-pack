# pcb status

Current task: NextPCB orders: flex gold via support email (PCB-27), then Zep Pay-by-Other for all 3 (PCB-22)
Blockers: NextPCB: flex ASA14 re-review after the gold change (PCB-27)
Next step: when ASA14 is Waiting for Payment, verify every Process Detail line (3 µin, RA, stiffeners, laser), then the Zep package for all 3 (PCB-22)
Idle-ok: waiting on NextPCB flex re-review (PCB-27)

Last result: 9 Dec 17:10 UTC: NextPCB made flex gold 3 µin ($225.08), re-review in progress; Gretchen PI all 3 $1,355.27 (pre-gold), 11–16 working days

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

