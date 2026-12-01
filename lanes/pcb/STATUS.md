# pcb status

Current task: BMS 066c80a9 (pass 9 N1, N3 done) waiting for the short re-look; 3-week schedule
Blockers: Chris: issue PCB-8 (how the flex taps are fused), PCB-7 (swap LED pixel, dimmer); main-battery: re-look at N1-N3 on BMS 066c80a9
Next step: NextPCB LED re-quote (draft 4, 6/6 mil, J1 and F1 out, stocked pixel); BMS fab files on pass

Last result: BMS N1, N3 edited (DRC 0 errors), documents N2, N4, N5 done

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

