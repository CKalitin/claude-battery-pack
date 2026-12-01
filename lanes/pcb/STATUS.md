# pcb status

Current task: LED draft 4 done (review 4 closed, gates pass, plants caught)
Blockers: none (vendors: PCBWay assembly review, NextPCB manual prices)
Next step: all waiting: PCBWay assembly and parts price, NextPCB J1 and F1 prices, parts for coupon and FH12 fit, a board for the self-test
Idle-ok: PCBWay and NextPCB prices due 2026-12-01 to -02 (checked 03:25 UTC, no change); everything else needs parts or Chris
Last result: LED draft 4 md5 9c3e5c4c: 0 open, 33 mV at 2 A, GND-fuse bypass closed and gated; PCBWay passed the new BMS boards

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
