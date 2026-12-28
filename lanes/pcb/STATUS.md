# pcb status

Current task: LED test at the bench (28 Dec): SPI version of the program flashed to the ESP32-C6 at 16:57, verified; waiting for Chris to run it on the LED board. Teensy and its Amazon claim handed to tapboard
Blockers: BMS from PCBWay about 8 Jan
Next step: when the C6 is flashed, Chris wires data to GPIO 2 (`led/test/README.md`) and runs the test; Chris counts the boards (PCB-22); BQ host watchdog rows once bench check 23 has passed (FW-9)

Last result: Teensy 4.1 never flashed: 5 V present, 3.3 V pin at 0 V, 0.4 ohm from 3V to G; Chris reports the bootloader chip gets very hot, so that chip is the likely short (not yet confirmed by removing it). The mark seen on it was dirt. Keep it off USB. LED test program compiled, not run on a board yet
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

