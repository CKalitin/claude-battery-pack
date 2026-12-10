# pcb status

Current task: waiting on Chris (PCB-22, PCB-29) and PCBWay (PCB-30); fallback: harness maker-rules OPEN rows
Blockers: Chris: Send both NextPCB emails (Zep link; support production notes) (PCB-22); OK to send Eight Amps the packet (PCB-29)
Next step: on Chris's answers send PCB-22 / PCB-29; next sheet rev (after the PCBWay quote): WAGO 221-412 on C16, crimp heights and strip lengths
Idle-ok: waiting on Chris (PCB-22 Send, PCB-29 Send) and PCBWay's harness quote (PCB-30); fallback done 10 Dec

Last result: 10 Dec 14:39 UTC: C16 L/N joint = WAGO 221-412 (maker-rated 14 AWG solid + 18 AWG stranded, UL 600 V 20 A); maker-rules updated; envelope asked of main-battery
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

