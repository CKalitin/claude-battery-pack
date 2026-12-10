# pcb status

Current task: NextPCB package GE8255116 to Zep (PCB-22), PCBWay harness quote (PCB-30), Eight Amps packet (PCB-29)
Blockers: Chris: Send both NextPCB emails (Zep link; support production notes) (PCB-22); OK to send Eight Amps the packet (PCB-29)
Next step: on Chris "Send both" (PCB-22): send zep11.txt as reply to Zep msg 1a254f51fed0de89 and nextpcb-support-notes.txt to support@nextpcb.com; post PCBWay harness quote on PCB-30 and MB-27 when it comes
Idle-ok: waiting on Chris (PCB-22, PCB-29) and PCBWay (PCB-30); checked 10 Dec 10:07 UTC

Last result: 10 Dec: PCBWay harness reply sent (PCB-30 wait); PCB-22 Zep email split per Chris (sponsorship only), support notes email drafted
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

