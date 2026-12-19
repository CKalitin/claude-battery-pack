# pcb status

Current task: none active; all waiting
Blockers: Chris: pick the Wi-Fi antenna on PCB-36; NextPCB: release flex order ASA14; PCBWay and NextPCB: rev X cable prices (PCB-30); Zep: sponsorship reply
Next step: post rev X prices on PCB-30 and MB-44 when they arrive, then redo the Liam sponsorship draft; rev Y when main-battery sends the relay fix and the C14 move off node B (C05, C10, C11; update the buy list)

Last result: PCB-36 reasked: A (Abracon PRO-EX-348 28 mm stub on the same socket) recommended; no room inside for a hidden antenna (main-battery ray-cast)
Idle-ok: waiting on PCBWay and NextPCB (rev X prices), NextPCB (ASA14 release), Zep, main-battery (rev Y)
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

