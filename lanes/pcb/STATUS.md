# pcb status

Current task: BMS rev A quote: PCBWay online estimate done, firm quote needs an account and file upload; delta review of B23/B24 running (pcb-review-delta)
Blockers: Chris: firm PCBWay quote needs (1) a PCBWay account: do you have one, or will you sign up/sign in on the host Chromium? (2) OK to upload the gerbers, BOM and placement file to PCBWay
Next step: take the review verdict; on Chris's OK, upload for a firm quote (no purchase without a second OK)
Last result: e724ae2: C603 added, pad gaps set for black mask, DRC 0 errors, 0 open, parity 0; PCBWay estimate 283 USD + parts (not firm)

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
