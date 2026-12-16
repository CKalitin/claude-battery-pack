# pcb status

Current task: PCB-22: LED and flex paid at NextPCB (DFA answer sent); BMS at PCBWay $371.50, waiting on Liam for how $200 applies
Blockers: Chris: pay BMS at PCBWay (W703793AS1P19 and T-1P20, $200 credit, ≈ $171.50 plus shipping); Send NextPCB (REV.A1 LED pin reply; LED assembly on hold)
Next step: on Liam reply, post exact BMS amount for Chris to pay; watch NextPCB for more DFA questions; harness comparison when PCBWay quotes

Idle-ok: usage wind-down (ops, 16 Dec) until weekly reset ~16:00 UTC; waiting on Liam (PCBWay) and NextPCB replies
Last result: 16 Dec ~04:00 UTC: Chris "send both": NextPCB DFA reply (1a27d07b2417bf44) and Liam order numbers (1a27d07b81986eb8) sent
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

