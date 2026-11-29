# pcb status

Current task: BMS overnight pass: schematic reviewed and fixed (0 BLOCKER; M1/M2 fixed, commit 83f49be); board 140 x 65 placed (buck loop by hand), routing pass running; main-battery has the Mini-Fit placement in v17 (0 clashes)
Blockers: none
Next step: DRC to 0 errors / 0 unconnected, fab package (fab.py), independent layout review, final STATUS for Chris
Last result: spec/requests/pcb-bms-minifit.md (pin maps, connector + THT positions) accepted by main-battery (v17 2ee15b6)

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
