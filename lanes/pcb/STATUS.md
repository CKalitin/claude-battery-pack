# pcb status

Current task: BMS overnight pass: schematic complete (12 sheets, 217 parts, ERC 0 errors, commit 69b7b78), independent schematic review running (pcb-review-schematic); board 140 x 65 mm placed (47 %), Freerouting pass running
Blockers: none
Next step: DRC to 0 errors / 0 unconnected, apply schematic-review fixes, rebuild + reroute, fab package, layout review
Last result: DigiKey check 2026-11-29: every part active and stocked except Yageo 301k 0402 (-> Panasonic ERJ-2RKF3013X) and the DNP 10 pF; Mini-Fit Jr 0039301022/42/82 stocked

## Notes
- Project: `lanes/pcb/bms/` (design/intent.md, parts/, datasheets/, decisions.md). Size proof: `lanes/pcb/bms-area.md`. Skills: `lanes/pcb/skills/` (pcb-design, pcb-review), linked into `~/.claude/skills/`. kicad-happy v3.0.2 is the second reviewer.
- DigiKey API key at `~/.config/pcb-secrets/digikey.env` (mode 600, outside the repo). API stock numbers stay out of the repo (DigiKey terms).
- Key decisions (Chris, 2026-11-27):
  - board 95 × 55 mm final;
  - one connector per destination J1–J10;
  - precharge by 2 series P-FETs, same orientation;
  - firmware self-test instead of per-output LEDs;
  - USB-C for flashing;
  - zero-holding-current inverter remote (latching relay);
  - BMS fab PCBWay, or possibly NextPCB;
  - HVC rev 1.0 is the schematic style reference.
