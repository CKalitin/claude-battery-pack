# pcb status

Current task: NextPCB payment of all 3 boards via Zep Pay by Others (PCB-22); Eight Amps packet waits for Chris (PCB-29)
Blockers: Chris: click Pay Now (Pay By Others) in the open NextPCB checkout tab or reply "click it" (PCB-22); OK to send Eight Amps the packet (PCB-29)
Next step: after link exists, draft Zep email (all 3 orders, link, promo question, hand-fit notes), fresh review, put on PCB-22
Idle-ok: waiting on NextPCB flex re-review (PCB-27) and Chris (PCB-29)

Last result: 10 Dec 07:55 UTC: NextPCB confirmed flex 3 µin (Gretchen PI GE8254429); PCB-27 closed; checkout set: 7 items $1,533.49, DHL to Burnaby, Pay By Others; my Pay Now click was blocked by the permission check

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

