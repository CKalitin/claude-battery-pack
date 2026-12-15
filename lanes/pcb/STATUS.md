# pcb status

Current task: PCB-22: BMS moves to PCBWay (Chris decided); Gretchen, Zep, Liam emails drafted
Blockers: Chris: Send the three PCB-22 drafts (Gretchen split and confirm $400; Zep replacement $500 code, his code ends today; Liam ~$500 BMS sponsor); OK Eight Amps packet (PCB-29)
Next step: on Send: Gretchen (reply to her 02:16 GE8285990 mail, keep cc) then Zep (his code thread) then Liam (sponsorship thread); then pay page for LED and flex; zep20 thank-you after payment

Last result: 15 Dec 04:05 UTC: three drafts on PCB-22 (reviewed PASS); flagged $400 offer likely drops to $200 without BMS (~$700 sponsor total, LED and flex ≈ $161)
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

