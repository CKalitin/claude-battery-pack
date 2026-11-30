# pcb status

Current task: BMS simplification pass with main-battery (design/simplification.md proposed)
Blockers: main-battery: verdicts on the simplification cuts and the interface lock (routing waits for both)
Next step: apply agreed cuts, re-place, route through `heavy-run` with a 2 GB Java heap. Fallback queue while gated: dual-buffer datasheet audit, schematic edits for the cuts that need no answer (USB caps, pulls, status LED), fab-notes text
Last result: simplification table: 202 -> 169 parts, 78 -> 71 unique, 11 -> 9 connectors proposed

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
