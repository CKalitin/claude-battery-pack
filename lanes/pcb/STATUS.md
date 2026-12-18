# pcb status

Current task: PCB-30 rev X vendor emails (taylor5, gretchen24) waiting on Chris; PCB-34 waiting on NextPCB release
Blockers: Chris: OK the two rev X vendor emails on PCB-30 (Taylor, Gretchen); NextPCB: release flex order ASA14; Zep: sponsorship reply
Next step: on Send, reply taylor5 (attach revX xlsx + harness-quote-X.zip) and gretchen24 (attach zip); Liam redo after PCBWay rev X price

Last result: harness rev X reviewed (opus: 2 MAJOR, 6 MINOR fixed) and committed bd973027; PCB-30 reasked with the rev X drafts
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

