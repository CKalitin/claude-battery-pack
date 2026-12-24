# main-battery handoff (24 Dec 2026, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** NOT ready to order. Both final reviews (24 Dec, MB-52) say NOT RELEASABLE. Nothing may be paid or cut: MB-31, MB-44 and MB-48 are on hold.

## Exact next step: redesign (item 1 modelled 24 Dec, being checked; 2 and 3 not started)
Reviews: `docs/reviews/2026-12-24-final-fab.md`, `-build.md`.
1. **Cell thickness:** model CELL_T 36.7; EVE rev E 36.35 +/-0.50 (checked). Keep the enclosure and front datum fixed (STACK_L also sets TRAY_X and XL0), move cells and rear end plate, slot the rear features and pack busbars. Final value needs Chris's clamped-stack measurement.
2. **Inverter:** no base plate (checked, spec p. 6 and photo). Spacers >= 3 mm, screws from above into deck 2; keep deck 2's height. maker-rules row 72 is a false PASS. Re-check BMS tails to inverter >= 7 mm.
3. **C13/C14:** two 10 AWG each (2 x 2 PP45, 2 x 40 A fuses); choose the pack-end ring.
4. Mylar cap holes, G10 floor slots, pack-bar seat height: fab M1 to M3, still to check myself.
5. Full run, new lengths to pcb (C16, C06, C09, C02), rebuild the SCS cart, fresh review.
Waiting on Chris (MB-52): stack, terminal and collar measurements; inverter continuity (CN500-1 to DC minus beeps = delete C16's FG). Flex (pcb): fine as is if the 8 bare cells measure >= 290.7 mm; below that, move the busbar M3 taps to x -110.86, -73.91, 0, 73.91, 110.86 about T3 and keep T3 to J201 within +0/-2.6 mm. Send pcb the number. Later: one-evening build plan (decisions.md, 24 Dec).

## How the power leads work now
- C10 to C14 are straight runs and true arcs at 3 x OD (R 13.4). Corner points: `cad/harness17_arcs.json`, found by `cad/route_arcs.py` (compiled; about 5 to 10 min a wire). `harness17.DRESSED` keeps `wire_router.py` from moving them.
- If an end moves by more than 0.1 mm, `harness17.py` prints "ends moved, re-run route_arcs.py".
- C14 goes round deck 2's rear end, so the 19 Dec deck-2 notch is deleted. The relay didn't move.

## Open threads

- **Public repo:** vendor prices are public; emails, names, order numbers and addresses go in `private/`. Never rewrite the public history (Chris, MB-51).
- **Antenna stub:** Abracon PRO-EX-348. Thread depth 5.8 mm is read by scale ⚠️; signal check at first power-up, lid closed.
- **Review leftovers (MB-47/48):** relay twist test; outlet lead anchoring ⚠️; clearance WARNING must fail, with a positive control; PE rule prints 2, not 2.5; A2 trunk bend 0.8 x OD; SCS lid re-quote (FH-M4-12); DigiKey cart rebuild.

## Where things are
- **CAD:** `cad/tower17.py`, `bay17.py`, `harness17.py`, `run_tower17.py`, `clearance_v17.py`, `assembly_v17.py`, `export_web17.py`. Labels: `cad/labels.py`.
- **Skills:** `skills/mech-design`, `skills/mech-review`.
- **Private:** `private` (link into CKalitin/private-info): vendor mail, order details, SCS quote CSV. This repo is PUBLIC.

## Rules that bite
- Every build publishes. `git pull --no-rebase --no-edit`. Full runs: `heavy-run --alone`.
