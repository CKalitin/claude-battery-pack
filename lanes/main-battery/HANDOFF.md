# main-battery handoff (24 Dec 2026, 04:25 UTC, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** NOT ready to order. Both final reviews (`docs/reviews/2026-12-24-final-*.md`) say NOT RELEASABLE. The redesign they asked for is in the model; it has not been through a full check run. MB-31, MB-44, MB-48 on hold. Full list for Chris: MB-52.

ops lifted the CPU hold (24 Dec, 03:55 UTC): one job at a time through `heavy-run`. **Tell ops when the queue is done.** Pause again if ops asks.

## Next steps
1. Routes done: `cad/harness17_arcs.json` (all seven power leads).
2. Full run queued through `heavy-run --alone` (`ROUTE_ONLY=<wires whose ends moved> bash cad/full_run.sh`, log `~/renders/full_run.log`); fix everything `run_summary.py` lists.
3. New antenna renders on MB-53; never add `out/`.
4. To harness (owns cables, PCB-30; its quote requests went out 24 Dec with C06, C09, C16 marked "not final, within 50 mm": check that ours stay inside): lengths with datums for C06, C09, C13 x2, C14 x2, C16; whether C02 changes; whether C10-C12 may be cut.
5. The 5 busbar DXFs pushed in 440a7bb1 still have the OLD taps (exported before the move); the full run re-exports them. Commit them. Nothing waits for the taps (Chris: "It doesn't matter"): no recheck, no review item. New SCS cart (lid, plate_rear re-quoted), fresh independent review, lift the holds.
6. Later: one-evening build plan (decisions.md, 24 Dec).

**MB-28 (DigiKey): cart ready, in review.** 24 lines, CAD 298.83; Chris checks out. Lines: `docs/hardware-bom.md`, `lanes/pcb/sourcing/hand-fit-digikey.md`.

## Facts
- Cells: 291.4 mm in total; the flex needs >= 290.7 clamped and a suitable order, thin cells C00 and C02 at the ends (`docs/cells.md`). Busbar M3 taps moved halfway to the flex holes (±110.34, ±73.56 mm about T3).
- C13: 2151 inverter stud at 237 and 147 deg. C14: node B at 110 deg and an M4 thread at (-45.5, -66.5), ring PN10-8R-L at -10 deg. Wires stacked in the slot at y -27, z 283.8, 288.9, 294.0.
- Antenna: jack in the lid at (56, -47), coax coiled 3 turns under it, held by one cable tie.
- Leads are true arcs, R 13.4, corner points in `cad/harness17_arcs.json`.
- Review leftovers: SB175 polarity: meter it before wiring the mating plug (copper not held), relay twist test, clearance WARNING must fail, PE rule prints 2 not 2.5, A2 bend, stack-tolerance and G10-fit checks.
- Shopping: 4-10 N·m torque wrench and sockets, 500 V insulation tester, spare M3 tap, two 0.25 mm nylon antenna washers, deck-1 shim washers.

## Chris
No more measurements (24 Dec, decisions.md): slots stay, use the eight readings. Inverter test done by Chris (24 Dec, MB-52): CN500 pin 1 is joined to the shell, not to DC plus or minus, so C16 keeps its FG wire. Resistance about 6 MΩ to both poles (limit 1): passed, closed.

This repo is PUBLIC: private details only in `~/private-info/battery/`. Never rewrite its history.
