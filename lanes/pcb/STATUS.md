# pcb status

Current task: self-test done to the draft stage (host tests, ESP-IDF build clean); flex and LED renders sent
Blockers: none
Next step: waits on PCBWay and NextPCB prices (tomorrow), coupon and FH12 fit (parts), Chris on the LED +5 V limit. Fallback: full OTP table and LED frame code in the HAL
Last result: 66 host checks pass, 41 of 44 planted bugs caught; ESP-IDF 5.5 build clean (not run on hardware)

## Notes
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
