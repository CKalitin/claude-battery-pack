# pcb status

Current task: PCB-22: BMS to PCBWay; LED and flex at NextPCB; emails out, waiting on Gretchen, Zep, Liam
Blockers: Gretchen: LED and flex package and $400 answer; Zep: replacement $500 code; Liam: BMS sponsorship; Chris: OK Eight Amps packet (PCB-29)
Next step: mail watch; on Gretchen new package: verify contents and discounts, post total on PCB-22 for Chris to pay; zep20 thank-you after payment on Send

Last result: 15 Dec 04:40 UTC: Gretchen, Zep, Liam emails sent on Chris "Send all."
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

