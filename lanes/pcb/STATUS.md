# pcb status

Current task: NextPCB orders payable: Zep Pay-by-Other (PCB-22), flex gold when Edit Order unlocks (PCB-27)
Blockers: NextPCB: flex ASA14 review (Chris chose to wait for it, PCB-22 B)
Next step: recheck flex ASA14 ~03:00 UTC (Shenzhen day 01–10 UTC); when priced, set gold (PCB-27), then one Pay-by-Other package for all 3 to Chris
Idle-ok: waiting on NextPCB flex ASA14 review (Chris chose to wait, PCB-22 B); next cart check ~01:00 UTC 9 Dec; budget cap 98 % until Wed 10 Dec 17:00 UTC

Last result: 9 Dec 01:05 UTC: NextPCB cart checked, flex ASA14 still Under Review (no Edit Order); no vendor mail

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

