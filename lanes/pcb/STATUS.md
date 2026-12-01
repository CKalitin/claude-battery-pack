# pcb status

Current task: one fab plan for all three boards (PCB-7); LED front-fuse board build
Blockers: Chris: issue PCB-7 (read and approve the emails to Liam and Zep); PCBWay: BMS assembly audit; main-battery: cable drawings (Rev C)
Next step: helper pcb-PCB-7-two (2-assembled prices); LED fuse rebuild (~/pcb-work/ledf)

Last result: LED first fuse build failed gates (LED42 +5V cut off); fix queued. JLCPCB 2 LED boards 191.10 USD with J1. Thermistors by hand, 2 assembled of each, 5 bare flex (Chris)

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

