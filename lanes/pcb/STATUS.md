# pcb status

Current task: flex order ASA14 on hold for NextPCB EQ EQP046468 (behind login); PCB-30 three drafts waiting
Blockers: Chris: sign NextPCB back in (Google popup) so I can read the flex order's question (PCB-34); OK the three emails on PCB-30; Zep: sponsorship reply
Next step: after sign-in, download EQ zip from eqDetail id=217410, check vs flex files, draft answer, review, card on PCB-34

Last result: 09:47 UTC: NextPCB EQ on flex ASA14 (order on hold); NextPCB signed out (CAPTCHA or Google popup) -> PCB-34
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

