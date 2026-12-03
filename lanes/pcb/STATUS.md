# pcb status

Current task: NextPCB re-quote at 2 assembled with the new BMS BOM (helper); ESP32 build for the K1101 flag queued
Blockers: Liam: PCBWay BMS sponsorship; review agent: PCB-19
Next step: on Chris's word, draft the Liam ask; watch PCBWay's rev C BMS quote

Last result: PCB-19 swaps reviewed and live (bms.kicad_pcb 0ddd1e54); fw K1101 flag, 168 host checks pass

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

