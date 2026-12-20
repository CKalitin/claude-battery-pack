# main-battery handoff (20 Dec 2026, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md` for the current answer, `decisions.md` for Chris's decisions and `versions/v17-option-d/README.md` for the model, assembly order and checks.

**Current answer:** the CAD is published (https://projects.ckalitin.com/p/battery/3d). Orders wait on Chris (MB-28 to MB-33). The SCS order (MB-31) waits on deck 1 (MB-49).

## Exact next step
Chris's 3 CAD tasks (19 Dec) are done: full run p CLEAN, renders in MB-48 and PCB-36. One follow-up, not started (ops usage limit, 20 Dec): **relay push-ons with real sizes** (docs/harnesses.md, "Real parts").
1. `cad/harness17.py` line ~271: boxes to W 9.2 (along the tab width), H 6.3 (pins 30, 87) / 6.1 (85, 86), back end 25.7 / 22.6 mm from the tab root. Wire ends (`yb`, `yq`) move with them.
2. Power-wire OD to the real part (1332-10: 3.68, allow 4.45), bends 3 x OD; re-solve w_p1a and w_p1b with `route_arcs.py` (its `r` and `R` are fixed at 2.9 / 17.5 today).
3. `w_h5_acsense_a`: 22 AWG, leaves pin 30's push-on alongside C10 (one shared crimp, agreed with pcb); at most 172.8 mm crimp to crimp. Then a full run, and the final routes of C10, C11 and the three C05 leads to pcb (it waits for them) and the lengths to MB-48.
After that: cell stud height from Chris (MB-49).

## How the power leads work now
- C10 to C14 are straight runs and true arcs at 3 x OD (R 17.4). Corner points: `cad/harness17_arcs.json`, found by `cad/route_arcs.py` (compiled; about 5 to 10 min a wire). `harness17.DRESSED` keeps `wire_router.py` from moving them.
- If an end moves by more than 0.1 mm, `harness17.py` prints "ends moved, re-run route_arcs.py".
- C14 goes round deck 2's rear end, so the 19 Dec deck-2 notch is deleted. The relay didn't move.

## Open threads
- **MB-49:** stud height from Chris about 21 Dec, then deck 1 solid, then the SCS order.
- **Public repo:** vendor prices are public; emails, names, order numbers and addresses go in `private/`. Never rewrite the public history (Chris, MB-51).
- **Antenna stub:** Abracon PRO-EX-348. Thread depth 5.8 mm is read by scale ⚠️; signal check at first power-up, lid closed.
- **Review leftovers (MB-47/48):** relay twist test; outlet lead anchoring ⚠️; clearance WARNING must fail, with a positive control; PE rule prints 2, not 2.5; A2 trunk bend 0.8 x OD; SCS lid re-quote (FH-M4-12); DigiKey cart rebuild.

## Where things are
- **CAD:** `cad/tower17.py`, `bay17.py`, `harness17.py`, `run_tower17.py`, `clearance_v17.py`, `assembly_v17.py`, `export_web17.py`. Labels: `cad/labels.py`.
- **Skills:** `skills/mech-design`, `skills/mech-review`.
- **Private:** `private` (link into CKalitin/private-info): vendor mail, order details, SCS quote CSV. This repo is PUBLIC.

## Rules that bite
- Every build publishes. `git pull --no-rebase --no-edit`. Full runs: `heavy-run --alone`.
