# pcb status

Current task: none active (lane wrapped up for the battery switch, ops step 2)
Blockers: Chris: pick the Wi-Fi antenna on PCB-36; NextPCB: release flex order ASA14; PCBWay and NextPCB: rev X cable prices (PCB-30); Zep: sponsorship reply
Next step: on Chris's Send for PCB-30, send taylor6 + gretchen25 (sources/pcb-work/tmp-drafts) with C16 rev Y (+ rev Y Excel for Taylor); C12/C14 when main-battery sends 41R8 lengths, then rewrite the home-build buy list once (WAGO, JN418, 14 AWG solid, 41R8 and K05 go; Q2-F3X-1/4 and PN10-56R-D added); relay fix C05/C10/C11

Last result: cables rev Y pushed (e297e7e9): C16 strip 6 tinned, PE splice on lid stud, C15 PE 430, C17 80/120/310; 16 checks pass. PCB-36: answered the taped-wire question, card re-asked (A recommended)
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

Idle-ok: waiting on Chris (PCB-36 antenna pick, PCB-30 C16 follow-up send), vendor prices, main-battery C12/C14 lengths; ops restart after run j
