# pcb status

Current task: NextPCB re-issued the board order as GE8266581 (US $1,190.60); Zep's link needs replacing (PCB-22); Eight Amps packet (PCB-29); PCBWay harness quote (PCB-30)
Blockers: Chris: pick christopher.kalitin@gmail.com in NextPCB's Google sign-in popup on host Chromium (PCB-22; the email login needs a CAPTCHA); OK to send Eight Amps the packet (PCB-29)
Next step: once signed in, click Pay Now → Burnaby address → Pay By Others on GE8266581 (Chris OK'd 11 Dec), read the link, show Chris zep12.txt with it, then send

Last result: 11 Dec ~18:45 UTC: Chris OK'd pcb clicking Pay Now/Pay By Others on GE8266581; Zep draft reworded; NextPCB sign-in blocked on the Google popup (asked on PCB-22); ops told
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

