# pcb status

Current task: waiting on vendors (LED production at NextPCB, harness quotes, Zep sponsorship reply)
Blockers: Taylor (PCBWay): rev W harness quote; Zep: harness sponsorship reply; NextPCB: resume LED order after EQ2-1 approval, harness price
Next step: on Taylor's quote, post on PCB-30 and re-show the Liam email; watch NextPCB for LED release/shipping (PCB-22). fallback: none left that is not gated

Last result: 18 Dec ~02:50 UTC EQ2-1 approval sent to Gretchen on Chris's OK (msg 1a28710bc34e7f98); PCB-22 wait
## Vendor waits (no issue)
- JLCPCB Brand Advocate reply (applied 1 Dec, ex PCB-14).
- Canadian Circuits and Bittele sponsor replies (ex PCB-21, 4 Dec).

## Notes
- Firmware is owned by the firmware agent since 2026-12-03 (lanes/firmware/fw); pcb answers its hardware questions and reviews its safety logic.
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

