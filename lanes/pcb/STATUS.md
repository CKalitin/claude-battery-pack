# pcb status

Current task: split the NextPCB order: NextPCB $500 sponsorship (Zep, 14 Dec) for the boards it covers, PCBWay quotes and sponsorship (Liam) for the rest (Chris, 14 Dec)
Blockers: Chris: OK the Gretchen and Zep emails on PCB-22 (all three boards at NextPCB with coupons); OK to send Eight Amps the packet (PCB-29)
Next step: on OK send gretchen2 (reply to 1a2732deb7297bad) and zep18 (reply to 1a273471d51e9c20); then Chris clicks Pay Now -> Pay By Others (my click was blocked by the safety check)

Last result: 14 Dec ~07:35 UTC: checkout (Chris OK): the $400 is NextPCB SMT<=10pcs special offer, applied ourselves; all three $1,190.60 to Burnaby; coupons have no codes; Pay Now blocked by the safety check; drafts reviewed and on PCB-22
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

