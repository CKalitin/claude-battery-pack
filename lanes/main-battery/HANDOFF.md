# main-battery handoff (24 Dec 2026, 06:35 UTC, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** the cut parts are final and in the SendCutSend cart (USD 1,875.01 for 22 lines, plus 17 old lines Chris removes). The 06:20 check passed everything except leads: two tools and one fuse lift-out were blocked. Fix: inverter fuse (50 A) now on the INNER 2151 stud, charger fuse (30 A) on the outer; LOAD+ ring stays on the inverter stud. Five leads are being rerouted. No cut part changes.

ops gives server time: ask before a full round. **Tell ops when the queue is done.**

## Next steps
1. Reroute w_p2, w_p3, w_p1b, w_p3b, w_p4b (`route_arcs.py`, ROUTE_TOOLS keeps tools and fuses free), then the spline leads that touch them; `cad/toolpaths17.py` must say PASS.
2. `heavy-run --alone` full round (`SKIP_ROUTE=1 bash cad/full_run.sh`), fix what `run_summary.py` lists, commit, push.
3. Post MB-31 (total, 17 lines to remove, what to click).
4. Fresh independent review of the build side, then lift the holds on MB-44, MB-48; recheck MB-30 and MB-32.
5. Antenna renders on MB-53. Lengths to harness (C06, C09, C11, C12, C13 x2, C14 x2, C16; whether C02 changes); CN100 and CN500 plug in from above, CN301 from the side.
6. Later: one-evening build plan (decisions.md, 24 Dec).

**MB-28 (DigiKey): cart ready, in review.** CAD 287.57, link on MB-28; Chris checks out. Lines: `docs/hardware-bom.md`, `lanes/pcb/sourcing/hand-fit-digikey.md`.

## Facts
- Cells: 291.4 mm in total; the flex needs >= 290.7 clamped and a suitable order, thin cells C00 and C02 at the ends (`docs/cells.md`). Busbar M3 taps moved halfway to the flex holes (±110.34, ±73.56 mm about T3).
- C13: 2151 inner stud at 147 and 203 deg. C11: outer stud at 240 deg. C14: node B at 110 deg and an M4 thread at (-45.5, -66.5), ring PN10-8R-L at -16 deg. Wires stacked in the slot at y -27, z 283.8, 288.9, 294.0.
- Antenna: jack in the lid at (56, -47), coax coiled 3 turns under it, held by one cable tie.
- Leads are true arcs, R 13.4, corner points in `cad/harness17_arcs.json`.
- Review leftovers: SB175 polarity: meter it before wiring the mating plug (copper not held), relay twist test, clearance WARNING must fail, PE rule prints 2 not 2.5, A2 bend, stack-tolerance and G10-fit checks.
- Shopping: 4-10 N·m torque wrench and sockets, 500 V insulation tester, spare M3 tap, two 0.25 mm nylon antenna washers, deck-1 shim washers.

## Chris
No more measurements (24 Dec, decisions.md): slots stay, use the eight readings. Inverter test done by Chris (24 Dec, MB-52): CN500 pin 1 is joined to the shell, not to DC plus or minus, so C16 keeps its FG wire. Resistance about 6 MΩ to both poles (limit 1): passed, closed.

This repo is PUBLIC: private details only in `~/private-info/battery/`. Never rewrite its history.
