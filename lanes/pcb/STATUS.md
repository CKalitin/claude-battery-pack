# pcb status

Current task: BMS rev C1: adding LED current sense ILM→GPIO5 (Chris "Let's add it to the PCB"; helper pcb-PCB-23-ilm) then re-upload; LED power = 617 px ≤50 % lit, no power hardware change (pending review + Chris yes)
Blockers: none
Next step: when NextPCB prices B-AA10, reask PCB-23 to pay + Zep update card; 01:00 UTC report to ops; antenna line once main-battery gives the length

Last result: 21:40 UTC: power study 016c0e2d; 50 % plan posted; LED 617 re-spin paused for the usage budget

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

