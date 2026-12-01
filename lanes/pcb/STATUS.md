# pcb status

Current task: none in hand; coupon bend test and coupon fab files ready
Blockers: none (vendors: PCBWay assembly review, NextPCB manual prices)
Next step: all waiting: PCBWay BMS assembly and parts price; parts for FH12 fit; a board for the self-test; Chris: coupon order when he wants it
Idle-ok: PCBWay parts price due 2026-12-02; LED quote in, everything else needs parts or Chris
Last result: NextPCB LED quote done: 796.54 USD promo (996.54 list) before shipping, parts 18 days; flex JLC 101.39, NextPCB 211.58, PCBWay 282.08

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
