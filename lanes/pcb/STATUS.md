# pcb status

Current task: NextPCB EQ2-1 (17 Dec): LED working Gerbers to approve, order on hold; my diff says they match (standard fab changes only); independent review running, then ask Chris on PCB-22
Blockers: Chris: pick which harness emails to send on PCB-30 (Zep, Liam, Taylor); NextPCB: harness price, LED EQ release
Next step: lean overnight (ops budget): only required work before 08:00; on Chris PCB-30 answer send chosen emails; post NextPCB prices without C18; Backplane trial only on a next new board if Chris wants (no LED rev D)

Last result: 17 Dec 16:xx UTC: EQ2-1 working Gerbers compared layer by layer (pcb-work/nextpcb/eq2-1217/findings.md): all holes present, no copper added inside board, inner NFP removal only, one +5V via 0.25 instead of 0.3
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

