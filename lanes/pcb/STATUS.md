# pcb status

Current task: checking PCBWay's photos of the first assembled BMS board (2 Jan); they wait for an answer before finishing the rest
Blockers: PCB-40: Chris approves the reply to PCBWay (they reopen Sun 3 Jan 18:00 Vancouver); the BMS ships after that, date recalculated
Next step: when Chris answers PCB-40, send the reply in the same mail thread (draft: ~/private-info/battery/pcb/eq-bms-20270103/reply-draft.txt), then check the close-ups before shipping

Last result: first BMS board, photos: all 169 parts present, none seen reversed (own check and independent review); D802, D1002, U1201 unreadable, scratch by F202, R911 half soldered
Idle-ok: waiting on Chris (PCB-40) and PCBWay
## Vendor waits (no issue)
- JLCPCB Brand Advocate reply (applied 1 Dec, ex PCB-14).
- Canadian Circuits and Bittele sponsor replies (ex PCB-21, 4 Dec).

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

