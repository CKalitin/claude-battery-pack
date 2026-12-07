# pcb status

Current task: NextPCB LED and BMS payable (USD 952.81, PI GE8218158); Zep sponsorship codes; flex finger gold decision
Blockers: Chris: PCB-22 (send Zep the order numbers and ask for the sponsorship codes?); NextPCB: flex ASA14 review (then gold → ENIG 3 µin), BMS parts; PCBWay: T-1P18 final quote
Next step: when ASA14 shows Edit Order: set ENIG 3 µin, post price; act on PCB-22 answer
Idle-ok: waiting on Chris (PCB-22 Zep email, NextPCB sign-in) and NextPCB (BMS + flex review, BMS parts price); Mon Dec 7

Last result: Dec 7: PCB-27 decided A; NextPCB flex gold max 3 µin (+$41.97) posted, waits on review to edit; NCU18 land row closed (FAIL accepted); bench checks 19–20 added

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

