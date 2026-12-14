# pcb status

Current task: split the NextPCB order: NextPCB $500 sponsorship (Zep, 14 Dec) for the boards it covers, PCBWay quotes and sponsorship (Liam) for the rest (Chris, 14 Dec)
Blockers: Chris: OK the Zep and Liam emails for the board split (PCB-22); OK to send Eight Amps the packet (PCB-29)
Next step: on Chris OK send Zep (zep15) and Liam (liam15); re-make the NextPCB package with LED and flex; PCBWay rev C1 BMS parts review (W703793AS1P19 / T-1P20)

Last result: 14 Dec ~07:10 UTC: split plan on PCB-22 (LED and flex at NextPCB ~$476 under Zep $500; BMS to PCBWay ~$465, rev C1 uploaded W703793AS1P19/T-1P20); both emails reviewed and on the card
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

