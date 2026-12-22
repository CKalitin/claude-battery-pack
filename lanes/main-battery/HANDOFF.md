# main-battery handoff (22 Dec 2026, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** CAD published (https://projects.ckalitin.com/p/battery/3d). Orders wait on Chris (MB-28–33, MB-49).

## Exact next step
Run y CLEAN (22 Dec): solid deck 1 (no stud holes), stud 15.2 mm (Chris photos), relay push-ons real size, all 10 AWG at 1332-10 (OD 4.45 allow, bend R 13.4 in route_arcs and harness17.R10), relay at post (-132, -6). Lengths sent to pcb and MB-48 (C10 81, C11 253, C05 109/85/107). Waiting: pcb cut lengths; Chris picks A on MB-49. Then SCS order (MB-31). Full run from scratch: run_tower17 --export, wire_router 8, route_arcs 3 w_p1a,...,w_p4, then SKIP_ROUTE=1 full_run.sh. Allowed: w_p2 touching H1 leads (1.7 mm).

## MB-49 (Chris: pick A)
Studs ~19 mm above the can (caliper), boss 3.4, so 15.2 above the face; deck 1 at 21.3: ~6 mm clear. Raising +4.5 failed (run q).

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
