# pcb status

Current task: NextPCB boards GE8266581 (Zep to pay, PCB-22; DFA pre-review, PCB-31); PCBWay harness reference images (PCB-30); Eight Amps packet (PCB-29)
Blockers: Chris: Send the PCBWay reference-image reply (PCB-30); OK to send Eight Amps the packet (PCB-29)
Next step: on PCB-30 Send, reply to Taylor with the PDF; if Zep hasn't paid by ~19:45 UTC 12 Dec, re-make the Pay-by-Others link (HANDOFF NOW); fallback: OPEN maker-rules rows

Last result: 12 Dec 14:00 UTC: node B (C12/C14) needs a 90 deg up-turned M8 ring; Klauke 41R8 is the only catalog part found (tip and width over the envelope), and main-battery is fit-checking it in CAD; C11/C13 take the straight Panduit PN10-56R-D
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

