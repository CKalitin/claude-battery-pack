# pcb status

Current task: PCB-21 reasked (A Canadian Circuits only / B all three / C none); harness quotes out (NextPCB rev T+U diff, PCBWay email sent with U); vendor replies
Blockers: none
Next step: check harness quotes against bundle rev T when posted; act on PCB-21 answer

Idle-ok: waiting on Christopher (PCB-21 A/B/C), NextPCB + PCBWay harness quotes, PCBWay BMS review/Liam, Zep flex confirmation
Last result: 18:21 UTC: PCB-21 answered (all over $1k at 5 boards); drafts: HVC role + ckalitin.com; quote README trimmed (3224f91)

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

