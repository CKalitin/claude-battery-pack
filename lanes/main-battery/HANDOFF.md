# main-battery handoff (22 Dec 2026, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** CAD published (https://projects.ckalitin.com/p/battery/3d). Orders wait on Chris (MB-28 to MB-33); SCS (MB-31) waits on MB-49.

## Exact next step
**The build is broken (real data):** relay push-ons are now real size (`harness17.py` RELAY_BACK 25.7/22.6; sense wire 22 AWG crimped with C10), and the relay moved 3.5 mm toward −y (`tower17.RELAY_POST` −9.5, deck-2 post follows). `route_arcs.py 3 w_p1a,w_p1b` still can't fit w_p1b: its tabs point +y, the receptacle back ends at y ≈ 57, and a 10 AWG lead at R 17.4 has no room to U-turn before the +y wall (y 79): arcs land at y 89 (run t). Next: re-orient the relay (tabs −y or up, or the relay turned 90°) so both 10 AWG leads leave without a U-turn; then route_arcs, full run (scratchpad script: export, wire_router 8, route_arcs, full_run.sh), lengths of C05/C10/C11 to pcb and MB-48. Chris told not to cut C05/C10/C11 or order push-ons until then.

## MB-49 (with Chris, state you)
Studs measured ~20 mm (Chris 21 Dec). Deck 1 solid at its old height (holes deleted), 1.26 mm over the tips; run r PASS. Raising it 4.5 mm failed (run q: BMS headers into the lid, flex 1.9 short). Asked: keep (stud ≤ 20.5 on caliper) vs raise.

## Answered 22 Dec
Docan's 7 free busbars (~1 mm Al): not used, keep SCS copper. Inverter photos match (PP45 pairs, 40 A blade fuse, CN500 AC end); ⚠️ the M-screw by the PP45 not checked against our earth wiring. MB-37 border closed (paid nothing).

## How the power leads work now
- C10 to C14 are straight runs and true arcs at 3 x OD (R 17.4). Corner points: `cad/harness17_arcs.json`, found by `cad/route_arcs.py` (compiled; about 5 to 10 min a wire). `harness17.DRESSED` keeps `wire_router.py` from moving them.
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
