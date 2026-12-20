# pcb status

Current task: none active; PCB-34 waits on Chris's NextPCB sign-in
Blockers: Chris: sign in to NextPCB or choose the short email (PCB-34, flex order NX-board14 still on hold, reminder 20 Dec); PCBWay and NextPCB: cable prices, C16 to rev Y (PCB-30); [NextPCB sponsor contact]: sponsorship reply
Next step: once signed in, paste the approved answers on the flex question page (PCB-34); post cable prices on PCB-30 and MB-44 when they arrive; C12/C14 when main-battery sends 41R8 lengths, then rewrite the home-build buy list once (WAGO, JN418, 14 AWG solid, 41R8 and K05 go; Q2-F3X-1/4 and PN10-56R-D added); relay fix C05/C10/C11

Last result: C16 rev Y follow-ups sent to both vendors. ledger recheck and order-number/contact cleanup done 20 Dec. PCB-36 decided (stub, Abracon PRO-EX-348; main-battery to model). Cables rev Y: 41R8 out, C12 330 / C14 200 on PN10-56R-D (HOLD for bend pass), C11 340; checks 16/16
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

Idle-ok: waiting on Chris's NextPCB sign-in (PCB-34), vendor prices (PCB-30), main-battery bend pass for C12/C14; buy-list rewrite next when active
