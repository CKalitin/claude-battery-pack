# pcb status

Current task: cable sheets rev Z and home-build buy list: independent review running
Blockers: NextPCB: release flex order NX-board14 (answers posted on the EQ page 20 Dec 05:30 UTC, PCB-34); PCBWay and NextPCB: cable prices, C16 to rev Y (PCB-30); [NextPCB sponsor contact]: sponsorship reply
Next step: fix review findings, rerun the 16 checks, then post the new buy list on MB-44; post cable prices on PCB-30 and MB-44 when they arrive

Last result: cables rev Z (e8d6f3d2): final 10 AWG routes, exact relay push-ons (Molex 19013-0033, Panduit DNF10/DNF18-250FIB), checks 16/16 on 17 cables; buy list rewritten (reports/home-build-buy-list.md), not yet reviewed. PCB-36 closed (stub antenna)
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

Idle-ok: waiting on the review of rev Z; then NextPCB's flex release (PCB-34) and vendor prices (PCB-30)
