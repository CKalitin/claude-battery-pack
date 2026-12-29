# pcb status

Current task: LED board 1 passed its test 28 Dec (all 617 pixels); demo with its own Wi-Fi page (LED-board, http://192.168.4.1) on the ESP32-C6 since 17:21, network seen by the server; waiting for Chris to try the page
Blockers: BMS from PCBWay about 8 Jan
Next step: when the C6 is flashed, Chris wires data to GPIO 2 (`led/test/README.md`) and runs the test; Chris counts the boards (PCB-22); BQ host watchdog rows once bench check 23 has passed (FW-9)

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

