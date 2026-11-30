# pcb status

Current task: BMS rev A layout rework (more layout time), resumed after the VM restart: closing pass r7's open power nets on a copy
Blockers: none
Next step: after restart, resume from route-work/bms.r7-clean.kicad_pcb (committed bms.kicad_pcb = best clean r4-final2b, 21 in-pad vias by viapad.py re-run 2026-11-30; fab-notes/review say 20, reconcile): close 4 open power nets + 18 in-pad vias (scripted U501/U401 escapes, placement room), DRC 0 + viapad 0, then fresh review; keep Freerouting runs small on 6 GiB (ordering NOT done)
Last result: routing rules tested (bms/design/routing-rules-experiment.md): check-at-import KEEP (10 s, would have caught B1 2 h earlier); incremental KEEP for local fixes (17 s vs 11-56 min) but not for congested corridors (did not converge); script-first KEEP (plane in-pad vias 110 -> 0) but r7 still 18 in pads / 4 open after clean-up. Skill updated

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
