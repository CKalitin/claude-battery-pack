# pcb status

Current task: PCB-22 NextPCB order (all three boards, Zep $500 code applied, $665.60): Chris pays; then Zep thank-you and publicity
Blockers: Chris: pay PCB-22 (US $665.60, payment page open in Chromium, Zep's code applied); OK to send Eight Amps the packet (PCB-29)
Next step: after Chris pays: verify paid, close the payment tab, send Zep thank-you (zep19.txt) on his OK; publicity drafts in lanes/pcb/publicity-nextpcb.md

Last result: 15 Dec 00:50 UTC checkpoint: no new NextPCB/PCBWay/Eight Amps mail; NextPCB order not paid yet (Zep said his code is good through 15 Dec)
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

