# pcb status

Current task: waiting: Chris on PCB-30 (which harness emails), NextPCB (1/2-set harness price, LED EQ release); no vendor reply since 16 Dec (17 Dec check: promo only)
Blockers: Chris: pick which harness emails to send on PCB-30 (Zep, Liam, Taylor); NextPCB: harness price, LED EQ release
Next step: on Chris's PCB-30 answer send the chosen emails (Taylor with harness-quote-W.zip); post NextPCB prices without the C18 line; LED20 dot in next LED rev

Last result: 16 Dec: harness rev W (86fe01b0): C16 WAGO pair moved to main-battery's solid-fit spot, L/N tails 65; C18 removed (no J9 on the BMS board, B31); new chk_board; PCB-30 card reasked with rev W drafts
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

