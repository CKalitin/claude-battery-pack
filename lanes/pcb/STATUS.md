# pcb status

Current task: PCB-30 rev X harness package (MB-44: vendor builds only Mini-Fit/JST cables); drafts in review
Blockers: Chris: OK the two vendor emails on PCB-30 (Liam held until MB-44 settles scope); NextPCB: release flex order ASA14; Zep: sponsorship reply
Next step: on review PASS, reask PCB-30 with taylor5 + gretchen24 (rev X); Liam after PCBWay rev X price

Last result: sheets rev X committed 5bedfe85 (vendor set C02,C04,C06-C09,C16; C16 stripped ends; C11-C14 rings PN10-56R-D / Klauke 41R8; C13 340)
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

