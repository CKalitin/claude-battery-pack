# pcb status

Current task: independent reviews running: BMS layout A (PCB-15), flex tail 2 (PCB-7); LED REV B files queued behind main-battery's run
Blockers: main-battery: re-run with R911's box; Liam and Zep: replies
Next step: fix review findings, take layout A live after main-battery's run, fab files, cable lengths

Last result: LED no-hole board reviewed, 0 blocker, 0 major, DRC clean (PCB-7); layout A copy 0 errors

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

