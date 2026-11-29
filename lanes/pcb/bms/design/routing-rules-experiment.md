# Routing rules: tested on the BMS rev A board (2026-11-29)

Chris (via ops, 2026-11-29): test three candidate rules from ops's review of the first overnight layout, keep the ones that help, record them with numbers. The overnight pass spent about 8.5 h waiting on full Freerouting re-runs.

All runs: KiCad 10.0.8 headless, Freerouting 2.6.0 (6 threads, 7-core VM). DRC is kicad-cli with the project rules (`bms.kicad_dru`); "in pads" is `gen/viapad.py` (a via hole within 0.1 mm of an SMD pad's mask opening). Scratch copies: `BMS_PCB` / `BMS_WORK` overrides in `route.py`. ⚠️ T1-B and T1-A ran while a full Freerouting pass shared the CPU, so their times are upper bounds.

## Rule 2: check early (DRC + via-in-pad gate right after every route import)
| Board (saved, UTC) | In pads | DRC errors | Unconnected |
|---|---|---|---|
| pass 3 import + finish (12:37) | 172 | 6 | 2 |
| pass 4 import (14:21) | 213 | 5 | 3 |
| pass 4 finished (14:27) | 212 | 0 | 0 |
| pass 5 import (14:54) | 195 | 1 | 8 |
| pass 6 import (16:00) | 179 | 3 | 4 |

- Cost: via-in-pad gate 1.0–1.5 s, DRC 6.5–8.8 s per board.
- Benefit: the gate would have caught B1 (vias in pads) at the pass 3 import (12:37). Review caught it at 14:40, after a full re-route (pass 4, 48 min), the finishing chain, a fab build and a reviewer run on a defective board.
- It also caught something DRC alone can't see. In T1-B, Freerouting routed a Default net (D1002-K) at 0.25–1.19 mm from the locked 1.25 mm RLY_X route. Only a DRC run right after the import shows that.
- **Verdict: keep.** ~10 s per import.

## Rule 1: incremental re-routing (keep the routed board, rip and re-route only the affected nets)
| Fix | Incremental | Full re-route |
|---|---|---|
| T1-A: M1, a 0.5 mm F.Cu link C301 → U301 VIN, applied to the routed pass 4 board | **17 s**, DRC 0 / 0 unconnected, no other track touched | last night: pass 5 (11 min, 10 unrouted) and pass 6 (~40 min); a full pass is 11–56 min + 2–30 min finishing |
| T1-B: the 1.25 mm CHG_RLY_X corridor through congested routing, applied to the pass 3 board (lock the known path, rip the conflicting nets) | 4 steps, ~23 min: grid router (234 s, 7 open) → Freerouting on the open nets only (590 s, 2 open, 10 errors) → grid router (184 s) → Freerouting (380 s). **Did not converge**: 2 long SPI/NTC nets open, 14 clearance errors (D1002-K vs RLY_X) | pass 4: 48 min Freerouting + ~30 min finishing → DRC 0 / 0 unconnected (with 212 in-pad vias, fixed later) |

- The incremental Freerouting step (`gen/fr_complete.py`) only works if the session's target-net wires are copied onto the board. Importing the session into the real board wipes every existing track (329 unconnected once).
- **Verdict: keep, scoped.**
  - Incremental for a local change: a new or moved track, a few nets, no corridor through dense routing. Seconds instead of an hour, and reviewed copper stays reviewed.
  - When a change has to push through congested routing (here a high-clearance net across the SPI fan-out), lock the change as a pre-route and re-route fully. Better still, give it room in placement first.

## Rule 3: script power and critical nets first, Freerouting only for the leftovers
| Pass | What was scripted | Freerouting | In pads at import | Unconnected at import | After dog-bone + finish |
|---|---|---|---|---|---|
| pass 4 | pre-routes (buck PGND, U701 +5V, relay path), 12 power vias | fanout on, 435 nets, 48 min | 213 (110 GND/+BATT, 87 signal, 15 power) | 3 | 28 in pads, 0 open (~1 h of dog-bone/rip iterations; 20 in the end) |
| pass 7 | the same + `fanout.py`: its own via beside every GND/+BATT SMD pad (123 vias, 1 s) | fanout off, 307 nets, 56 min | **87** (all signal/power, no plane vias) | 9 | 111 s → **18** in pads (7 on U501's module pins), 4 open (VBUS, U302 MODE, +5V), 2 track-width errors |

- Scripting the plane vias removed the whole plane category: 110 → 0. It cost 1 s and left DRC clean before routing.
- It did not reduce routing time: 56 min vs 48 min, with the optimiser at ~15 min per pass. It did not reduce open connections either (9 vs 3): Freerouting without fanout leaves more power connections open.
- What remains are signal and power vias at fine-pitch rows (U501 module pins, 0402 parts next to them). The rule's logic, script what Freerouting does badly, points next at scripted escapes for U501/U401 and the power nets (VBUS, +5V branches), not at more Freerouting.
- **Verdict: keep.** Script plane connections always. Script more (power, fine-pitch escapes) until Freerouting is left with plain low-speed nets.

## Combined rule as recorded in the skill
`skills/pcb-design/references/layout.md` §4, "Routing workflow rules (tested)".
