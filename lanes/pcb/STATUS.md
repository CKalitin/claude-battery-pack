# pcb status

Current task: self-test firmware draft plus fault log and monitor loop (79 host checks, ESP-IDF build clean, not run on hardware)
Blockers: none (vendors: PCBWay assembly review, NextPCB manual prices)
Next step: all waiting: PCBWay assembly and parts price, NextPCB J1 and F1 prices, parts for coupon and FH12 fit, a board for the self-test. Fallback: wire GPIO10 and the BQ CRC counter into the monitor
Last result: PCBWay passed the new BMS board files (P7, 117.70 USD, payable); assembly and parts still under review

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
