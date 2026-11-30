# pcb status

Current task: rev B quotes in (NextPCB firm 678.19 + shipping; PCBWay calculator 274.93 + parts)
Blockers: ops: may pcb use PCBWay "Save to Cart" and upload files to get its parts price (no order, no payment)?
Next step: PCBWay parts price if ops allows the cart step; otherwise wait for Chris on ordering and J209
Last result: rev B fab files md5 7a54acfe, verified by main-battery; NextPCB 678.19 USD + shipping (66/66 parts), PCBWay 274.93 + parts; nothing ordered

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
