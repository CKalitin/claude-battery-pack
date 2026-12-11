# pcb status

Current task: boards at NextPCB (GE8266581): Zep has the new link (PCB-22); DFA pre-review email (PCB-31); Eight Amps packet (PCB-29); PCBWay harness quote (PCB-30)
Blockers: Chris: Send/Skip the DFA pre-review email to NextPCB support (PCB-31); OK to send Eight Amps the packet (PCB-29)
Next step: watch for Zep's payment of GE8266581 (link may expire ~19:45 UTC 12 Dec); on PCB-31 Send, email support-dfa.txt to support@nextpcb.com

Last result: 11 Dec ~20:10 UTC: new GE8266581 link sent to Zep (Chris: Send); PCB-22 → wait; PCB-31 opened (DFA pre-review email)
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

