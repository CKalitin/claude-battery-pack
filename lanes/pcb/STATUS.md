# pcb status

Current task: fresh review of BMS layout A pass 2 running (PCB-15); LED REV B files done
Blockers: main-battery: run with R911's final box, MB-16 strip; Liam and Zep: replies
Next step: act on the review, then layout A live after main-battery's run, fab files and re-uploads; adopt flex tail 2 and plot its fab set (no order)

Last result: flex tail 2 live (08095e83), gates OK, fab set plotted, nothing ordered; layout A pass 2 copy cd7577a1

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

