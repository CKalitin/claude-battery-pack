# pcb status

Current task: PCB-37 re-asked after the 24 Dec restore (LED sample approval lost); post it on NextPCB EQ page when Chris taps
Blockers: Chrome down (host reboot needed, ops) blocks posting the PCB-37 approval on NextPCB; PCBWay cable price (PCB-30); flex release (PCB-34)
Next step: C05 push-on current rating (Panduit DNF18 has none; TE 108-2043 blocked 403), then C05 quote to the vendors with Chris OK; cable prices to Chris on PCB-30 when PCBWay and C16 arrive (NextPCB coupon expires about 31 Dec)

Last result: cables rev AA (22 Dec): main-battery run y routes, piggyback deleted, C10 and AC_SENSE crimped in one DNF10 on pin 30; independent review 0 blockers, 2 majors fixed; checks 16/16; C10-C14 HOME BUILD; buy list CAD 212 posted on MB-44, cleared to order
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

Idle-ok: waiting on vendors (PCB-30, PCB-34)
