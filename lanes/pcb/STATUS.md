# pcb status

Current task: PCB-22: LED and flex paid at NextPCB; BMS to PCBWay (Liam ~$200 accepted), waiting on its audit
Blockers: PCBWay: BMS assembly audit (T-1P20, est. 16-17 Dec) and harness quote
Next step: confirm NextPCB payment mail; on PCBWay BMS price, post BMS total on PCB-22 for Chris to pay, then send Liam the order number (draft first); harness comparison when PCBWay quotes

Last result: 16 Dec ~02:50 UTC: ListAgents shows no pcb helpers running (all mail checkers shut down); one-shot mail checks now use plain unnamed subagents
Idle-ok: waiting on PCBWay (BMS audit est. 16-17 Dec, harness quote) and NextPCB payment confirmation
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

