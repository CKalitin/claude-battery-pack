# pcb status

Current task: BMS on-board fuses: schematic generator done (netlist = spec, ERC 0 errors, built in /tmp/hwbuild, not in the repo yet); layout next
Blockers: none (vendors: PCBWay assembly review, NextPCB manual prices)
Next step: pass7_fuse.py: shift GV14 block 21 mm, F201 F202 at X 199.3, R1006 to J206, re-route 6 nets, gates, netdiff against 38a41502

Last result: fuse plan approved by main-battery (no connector or hole moves); board 38a41502 unchanged so far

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
