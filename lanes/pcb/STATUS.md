# pcb status

Current task: flex order ASA14 on hold for NextPCB EQ (answers ready on PCB-34); PCB-30 three drafts waiting
Blockers: Chris: OK the flex EQ answers on PCB-34 (order on hold) and the three emails on PCB-30; Zep: sponsorship reply
Next step: on Chris's Send, reply eq-asa14.txt to msg 1a2883661e920f72 (to joycelin, cc Gretchen); PCB-30 sends on his OK

Last result: 18 Dec 15:24 UTC: Gretchen chased the flex EQ (order on hold); posted on PCB-34. No other vendor or sponsor mail.
## Vendor waits (no issue)
- JLCPCB Brand Advocate reply (applied 1 Dec, ex PCB-14).
- Canadian Circuits and Bittele sponsor replies (ex PCB-21, 4 Dec).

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

