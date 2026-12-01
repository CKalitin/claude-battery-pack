# pcb status

Current task: final quotes for the main order (flex with necks, LED at JLCPCB, BMS at PCBWay)
Blockers: Chris: issue PCB-10 (send the sponsor follow-up, how to build the LED board); PCBWay: BMS file review 1-2 days
Next step: NextPCB flex quote with 10 parts fitted (3/3 mil, RA); LED pixel rotation in JLCPCB viewer; read PCBWay BMS review

Last result: neck flex adopted (bfb4f6e4, fab files regenerated); LED board carries SK6805-EC20 (10789528, gates pass)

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

