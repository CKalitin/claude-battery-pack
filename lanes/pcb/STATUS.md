# pcb status

Current task: orders ready except BMS parts price: LED REV C cart PASS (independent check); BMS C1+IMON waits NextPCB B-AA11 price; then one Zep email (Chris OK) and pay
Blockers: NextPCB: review BMS ASA16/AA11/B-AA11 + flex ASA14
Next step: on B-AA11 price: Zep email card (LED ASA17/AA12 + BMS ASA16/AA11) on PCB-22, ping Chris
Idle-ok: waiting on NextPCB review of BMS ASA16/AA11/B-AA11 and flex ASA14 (China workday from ~01:00 UTC Mon Dec 7)

Last result: 02:26 UTC: NextPCB signed out in host Chromium (login needs CAPTCHA); cart unreadable until Chris signs in (told ops); watching email for BMS/flex review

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

