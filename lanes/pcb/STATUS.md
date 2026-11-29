# pcb status

Current task: BMS rev A: re-review fixes done except 20 vias left in SMD pads; reviewer re-checking
Blockers: Chris: BMS rev A has 20 vias left inside SMD pads (191 moved out). Order resin-filled capped vias (POFV, extra cost) for the 5 boards, or give me more layout time to clear them? Details: lanes/pcb/bms/hw/fab-notes.md
Next step: reviewer re-check of M1/m1-m3 and B1 state; then POFV in the fab notes or re-place around U401/U501 per Chris (ordering NOT done)
Last result: r4 + dogbone: DRC 0 errors / 1 accepted warning / 0 unconnected / parity 0; C301-VIN F.Cu link + via (M1), D801 loop gone (m1), all 10 connector labels on silk (m2), 4 twin trunk vias (m3); skill updated with the via-in-pad rule (5c0fb1e)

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
