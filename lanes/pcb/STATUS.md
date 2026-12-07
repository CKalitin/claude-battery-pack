# pcb status

Current task: NextPCB LED and BMS payable (USD 952.81, PI GE8218158); Zep sponsorship codes; flex finger gold decision
Blockers: NextPCB: flex ASA14 still Under Review in cart (then gold → ENIG 3 µin, then Zep email PCB-22, then pay question PCB-27); PCBWay: T-1P18 final quote
Next step: when ASA14 shows Edit Order: set ENIG 3 µin, post price; act on PCB-22 answer
Idle-ok: waiting on NextPCB to unlock Edit Order on flex ASA14 (Shenzhen working day ≈ 01:00–10:00 UTC), and PCBWay T-1P18 quote; Dec 7–8

Last result: Dec 7 ~16:25 UTC checkpoint: flex ASA14 still "Under Review" in NextPCB cart (Awaiting Payment 9, unchanged) despite Gretchen's 15:33 "payable" mail; no new vendor mail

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

