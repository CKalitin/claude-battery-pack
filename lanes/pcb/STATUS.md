# pcb status

Current task: none active; all waiting
Blockers: Chris: OK the two rev X vendor emails on PCB-30 (Taylor, Gretchen); NextPCB: release flex order ASA14; Zep: sponsorship reply
Next step: on Chris's Send on PCB-30, reply taylor5 (revX xlsx + zip) and gretchen24 (zip); rev Y when main-battery sends the relay fix and the C14 move off node B (designs out the 41R8; C05, C10, C11; update the buy list)

Last result: home-build buy list (parts ~CAD 197, tools CAD 257-602; 41R8 and K05 back order to 8 Jan) on MB-44; C12-C14 wire now CNC Tech 1332-10 FEP (07c224b5)
Idle-ok: waiting on Chris (PCB-30 Send), NextPCB (ASA14 release), Zep, main-battery (rev Y relay fix); checkpoint cron deleted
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

