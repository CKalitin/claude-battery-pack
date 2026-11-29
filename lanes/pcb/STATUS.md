# pcb status

Current task: BMS overnight pass: fixing layout review (FIX THEN ORDER: 0 blocker, 3 major, 8 minor); rev-3 placement (J206 2x3) routed by Freerouting; finishing passes running
Blockers: none
Next step: rip-up + finish for the boxed-in CHG_RLY_X route (1.25 mm), then widen/trunk/silk, DRC 0, fab, mech report, re-review
Last result: CHG_RLY_X routed at 1.25 mm after rip-up (R1005 turned, X-MID 0.6 mm rule); 1 net (SH_SCK) + 1 clearance left before widen/trunk/silk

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
