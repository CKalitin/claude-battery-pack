# pcb status

Current task: flex tail round the 80 mm fan (MB-15), fab replies
Blockers: Chris: issue PCB-15 (LED connector family; positions); main-battery: lock positions in spec/interface.md; Liam and Zep replies
Next step: after the lock: place and route J203-J205 and R911 in short turns; flex after main-battery clean run

Last result: flex tail 2 done on a copy (5.38 mm to fan, T4-T5 96 ms est.); live flex is 5.9 mm short for v16-lite, not to be ordered
Idle-ok: waiting on main-battery run, Liam, Zep, Chris (MB-14); usage limit to Wed 10:00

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

