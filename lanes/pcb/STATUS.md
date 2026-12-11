# pcb status

Current task: NextPCB GE8255116 sent to Zep for payment (PCB-22); Eight Amps packet (PCB-29); PCBWay harness quote (PCB-30)
Blockers: Chris: click Pay Now → Pay By Others on NextPCB's new package GE8266581 ($1,190.60) so Zep gets the right link (PCB-22, being set up); OK to send Eight Amps the packet (PCB-29)
Next step: watch for Zep payment and support's reply (PCB-22); refresh the link if it expires unpaid; on Chris's Send, Eight Amps packet (PCB-29); PCBWay quote (PCB-30)
Idle-ok: waiting on Chris (PCB-22 Send, PCB-29 Send) and PCBWay's harness quote (PCB-30); fallback done 10 Dec

Last result: 11 Dec 08:06 UTC: NextPCB re-issued the order as GE8266581, US $1,190.60 (−$400 promos); comparison under independent review; ops asked about a hold note to Zep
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

