# pcb status

Current task: rev B route setup done (244 open); preliminary NextPCB re-quote while the schematic review runs
Blockers: main-battery: independent schematic review findings
Next step: apply review findings, then route via heavy-run (2 GB Java heap), then silk, gates, layout review, fab, re-quote
Last result: re-placed copy: DRC 0 errors, 0 via-in-pad, 249 unconnected, 175 of 175 silk labels (1 clipped-silk warning); H201 ring keep-out r 4.5 added; dual buffer not adopted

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
