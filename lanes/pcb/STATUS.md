# pcb status

Current task: LED protocol report (PCB-39): on hold, no rewrite until writing says which version Chris prefers (Gemini and Astra versions are being made). Unclear to Chris in version 2, the chain figure: "I'm not sure what the axes are ... What's reset? What's next?" and "I don't know why LED one knows given messages for it versus for it to pass on. Is there a wait period?" led_demo18 is live
Blockers: BMS from PCBWay about 8 Jan
Next step: fix what Chris reports from the games; Chris counts the boards (PCB-22); power assembled LED board 2; BQ host watchdog rows once bench check 23 has passed (FW-9)

Last result: LED board REV C works, 28 Dec 17:05; the half-dark board was a dead ground jumper
Idle-ok: waiting on vendors (PCB-22) and the boards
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

