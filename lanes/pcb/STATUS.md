# pcb status

Current task: BMS overnight pass: routing r4 (Freerouting with the 1.25 mm charger-relay X route locked in first)
Blockers: none
Next step: finish/widen/trunk/silk, DRC 0, fab package, mech report to main-battery, fresh layout re-review (ordering NOT done; needs Chris)
Last result: r3 + rip-up routed X at 1.25 mm but left 2 SPI nets unroutable at U401; X path now a locked pre-route (route.py PREPATHS), R1005 turned (placement NEAR)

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
