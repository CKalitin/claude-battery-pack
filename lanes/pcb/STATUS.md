# pcb status

Current task: PCB-22: all boards paid (NextPCB LED and flex; PCBWay BMS $230.51 with Liam $200); tracking deliveries
Blockers: Chris: Send NextPCB (LED rails Option 2 snap-off; LED board on hold; draft on PCB-22)
Next step: watch mail for NextPCB DFA release and both shipping notices, post tracking on PCB-22; harness comparison when PCBWay quotes (PCB-30)

Idle-ok: waiting on NextPCB DFA release and shipping notices; usage wind-down until weekly reset
Last result: 16 Dec ~09:55 UTC: NextPCB EQ on LED rails (V-score vs snap-off, 07:45, msg 1a27dd0160054f60); draft gretchen9 (Option 2); Clara proceeding with BMS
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

