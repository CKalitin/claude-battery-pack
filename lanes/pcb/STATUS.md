# pcb status

Current task: LED no-hole board building (queue); BMS connector order (PCB-15) waiting on B+ check; flex tail 2 (study) done
Blockers: main-battery: B+ length for the LED-coil-power order (PCB-15); Liam and Zep replies
Next step: LED gates and review after build; then BMS placement when locked

Last result: flex tail 2 centred fan, DRC 0 at 106 deg; LED no-hole routes all data links; connector order diagram posted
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

