# pcb status

Current task: final quotes for the main order (flex with necks, LED at JLCPCB, BMS at PCBWay)
Blockers: Chris: issue PCB-7 (who makes the LED board; ask PCBWay sponsorship?); PCBWay: BMS assembly audit
Next step: pcb-PCB-9-pcbway-flex (bare price); LED fuse build queued (~/pcb-work/ledf/build.log); then flex fab choice, LED re-quote with fuse

Last result: JLCPCB 2 LED boards 191.10 USD with J1 fitted, before shipping (PCB-7); thermistors by hand (PCB-9)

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

