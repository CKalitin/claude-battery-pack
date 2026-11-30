# pcb status

Current task: getting the firm PCBWay quote (upload Gerbers, BOM, placement; Chris OK 2026-11-30); stop before payment
Blockers: Chris: PCBWay has no Google sign-in; its sign-up needs a password and a CAPTCHA, which I cannot do. Please sign in (or sign up) at pcbway.com on the host Chromium and I will upload and get the firm price
Next step: NextPCB upload quote now; PCBWay upload once Chris is signed in
Last result: delta review ORDER, 0 blockers, 0 majors; DRC 0 errors, 0 open, parity 0; PCBWay estimate 283 USD + parts (not firm)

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
