# pcb status

Current task: NextPCB re-issued the board order as GE8266581 (US $1,190.60); Zep's link needs replacing (PCB-22); Eight Amps packet (PCB-29); PCBWay harness quote (PCB-30)
Blockers: Chris: say Send on PCB-22 (Zep email with the new GE8266581 link, posted word for word); OK to send Eight Amps the packet (PCB-29)
Next step: on 'Send', reply to Zep msg 1a26154326769468 with /home/claude/pcb-work/tmp/zep12.txt word for word, then draft the DFA pre-review acceptance for support@nextpcb.com

Last result: 11 Dec ~19:50 UTC: NextPCB signed in (Chris's popup click); Pay By Others link for GE8266581 made and tested (group_id 923026, \$1,133.90 before fee); old GE8255116 gone, unpaid; final Zep draft on PCB-22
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

