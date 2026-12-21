# pcb status

Current task: none active; cable sheets rev Z reviewed, findings fixed
Blockers: main-battery: new relay routes for C05, C10, C11 without the piggyback (later session); NextPCB: release flex order NX-board14 (PCB-34); PCBWay and NextPCB: cable prices (PCB-30); [NextPCB sponsor contact]: sponsorship reply
Next step: when the routes arrive: update C05/C10/C11, rerun checks, take line 6 off the buy list (line 7 becomes 8 pcs), repost on MB-44, get C05 quoted (Chris OKs the email)

Last result: NextPCB weekly update 21 Dec: LED board (NX-asm12) at electrical test, parts in inspection, ship est. 28 Dec (posted PCB-22); flex NX-board14 still "EQ in Progress" (posted PCB-34). Cables rev Z reviewed and pushed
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

Idle-ok: waiting on main-battery (relay routes) and vendors (PCB-34, PCB-30)
