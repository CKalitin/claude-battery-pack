# pcb status

Current task: BMS on-board fuses done on the board (md5 9894ab56); waiting for main-battery's interlock reviewer; re-quote as a new item meanwhile
Blockers: main-battery: fresh interlock verdict on 9894ab56 (board frozen until then)
Next step: apply the reviewer's findings (AC_SENSE to DDSG 0.30 mm first), then upload as a new PCBWay item

Last result: F201/F202 on board, DRC 0/0/0, netdiff = fuses and J203 only, BOM and fab files regenerated

## Notes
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

Idle-ok: board frozen for main-battery's interlock reviewer; re-upload held at its request, until the verdict
