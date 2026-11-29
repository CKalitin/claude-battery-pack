# pcb status

Current task: testing Chris's 3 routing rules (incremental re-route, check early, script power/critical first) with A/B runs on last night's real fixes; routing pass r7 (scripted plane fan-out) running
Blockers: none
Next step: incremental Freerouting tool (route only ripped nets, copy back their wires), re-test T1-B; rule 3 from r7; write results into the pcb-design skill
Last result: rule 2: via-in-pad gate 1 s + DRC 8 s would have caught B1 at r3 import (12:37) instead of review (14:40). Rule 1: M1 fix incremental 17 s, DRC 0 (vs full re-route 11-48 min); relay-corridor fix incremental with grid router left 7 unrouted (needs Freerouting on the ripped nets only)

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
