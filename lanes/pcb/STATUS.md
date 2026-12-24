# pcb status

Current task: BMS bring-up order: re-check findings fixed (aac8e900), reviewer checking the changed text
Blockers: NextPCB shipping of LED and flex, est. 28 Dec (PCB-22); BMS from PCBWay about 8 Jan
Next step: when the reviewer passes it, tell main-battery "clean" with the changed steps; then LED and flex shipping (PCB-22)

Last result: rev C does not open the contactor by itself if the ESP32 hangs with its pins high; the proposed fix is a BQ setting, one bench check needed (`bms/design/parts/gv14-driver.md` section 7a)
Idle-ok: waiting on the bring-up text check, Chris's host-watchdog decision (asked by firmware) and vendors (PCB-22)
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

