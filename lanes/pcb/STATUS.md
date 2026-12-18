# pcb status

Current task: PCB-33 harness guide (text drafted, renders from main-battery pending); side job for ops: review tapboard PCB tonight (due ~08:00 MST)
Blockers: main-battery: per-cable harness renders (PCB-33); tapboard: board ready for review; Taylor (PCBWay): rev W harness quote; Zep: sponsorship reply; NextPCB: LED release, harness price
Next step: on renders, finish lanes/pcb/reports/harness-guide.md, md2pdf, self-check (writing §11), post PCB-33 review; on tapboard ready, review and write ~/agents/tapboard/docs/review-pcb.md

Last result: PCB-33 opened, guide drafted (b/w 8 cables, 14 Dec per-cable prices); tapboard sent workflow and traps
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

