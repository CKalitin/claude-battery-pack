# pcb status

Current task: J202 (shunt) pin map changed to Chris's harness (B19): schematic done (ERC 0), re-routing its 5 nets on copies of both boards. Layout rework continues after
Blockers: main-battery: is asking Chris whether the J2 pinout is the plug's mating face (assumed) or the wire side; must be settled before any order
Next step: after restart, resume from route-work/bms.r7-clean.kicad_pcb (committed bms.kicad_pcb = best clean r4-final2b, 21 in-pad vias by viapad.py re-run 2026-11-30; fab-notes/review say 20, reconcile): close 4 open power nets + 18 in-pad vias (scripted U501/U401 escapes, placement room), DRC 0 + viapad 0, then fresh review; keep Freerouting runs small on 6 GiB (ordering NOT done)
Last result: J202 schematic, B19, pin table updated. ⚠️ committed bms.kicad_pcb and fab/ still have the OLD J202 nets: do not order from them. r7 copy: 4 -> 2 open after routing only its open nets

## Notes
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
