# pcb status

Current task: none; BMS bring-up order is final for the build plan (step numbers fixed)
Blockers: LED and flex in transit by DHL since 25 Dec, duty paid 26 Dec (PCB-22); BMS from PCBWay about 8 Jan
Next step: LED and flex arrive by DHL (PCB-22); BQ host watchdog rows once bench check 23 has passed (FW-9)

Last result: independent review of the BQ's OTP lists (25 Dec): encoding right, not cleared for writing until bench check 36 (temperature error, heat and overvoltage tests) has passed; 7.4 also needs check 23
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

