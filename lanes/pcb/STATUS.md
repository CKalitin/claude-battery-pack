# pcb status

Current task: overnight DFM: all fixes live (cables REV B, flex 8d907a96, BMS 1adaebb3, LED b6aedb2c); adversarial pass running; then main-battery summary and NextPCB re-uploads
Blockers: Liam: PCBWay BMS sponsorship; review agent: PCB-19
Next step: adversarial pass over all three, then per-item summary to main-battery; re-upload BMS, LED and flex at NextPCB

Last result: cables W3 conductor rule + min-length check (6343c6b): 9 wires too short, lengths with main-battery; adversarial fixes running; checked 08:55 UTC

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

