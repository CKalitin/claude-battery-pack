# pcb status

Current task: PCB-22: LED and flex at NextPCB (GE8287098, $160.58) to pay; BMS to PCBWay with Liam ~$200
Blockers: Chris: say Send Zep / Send Liam (drafts on PCB-22)
Next step: on Send: zep20 (Zep thread) and liam19 (reply to 1a2783fa75590225); confirm NextPCB payment mail; when PCBWay prices BMS (T-1P20) and harness, post BMS total (PCB-22) and harness comparison (PCB-30), then harness sheet rev

Last result: 15 Dec 20:15 UTC: closed stale PCB-7, PCB-18 (superseded by PCB-22), PCB-14, PCB-21 (vendor waits moved here); closed NextPCB tab after Chris paid
Idle-ok: waiting on Chris (Send Zep / Send Liam) and PCBWay (BMS audit est. 16-17 Dec, harness quote); harness sheet rev held until PCBWay quotes rev U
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

