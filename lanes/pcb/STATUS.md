# pcb status

Current task: teammate pcb-harness (made 24 Dec UTC at Chris's request) owns the harness: cable sheets, vendor quotes (PCB-30), buy list. First job: 1 or 2 sets from NextPCB, reply drafted for his OK. main-battery asked for its input
Blockers: PCBWay cable price (PCB-30); NextPCB shipping of LED and flex, est. 28 Dec (PCB-22); [NextPCB sponsor contact] reply
Next step: cable vendor choice to Chris on PCB-30 when PCBWay prices, by about 29 Dec at the latest (NextPCB coupon expires about 31 Dec); C05 push-on current rating, then its quote

Last result: 24 Dec: LED sample approved on the NextPCB EQ page (EQ closed, PCB-37 closed); flex released, in production since 23 Dec (PCB-34 closed); NextPCB cables USD 484.86 (1 set), 956.52 (2)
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

Idle-ok: waiting on vendors (PCB-30, PCB-22)
