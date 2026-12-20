# main-battery handoff (19 Dec 2026, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md` for the current answer, `decisions.md` for Chris's decisions and `versions/v17-option-d/README.md` for the model, assembly order and checks.

**Current answer:** the CAD is complete and published (https://projects.ckalitin.com/p/battery/3d). Orders wait on Chris (MB-28 to MB-33). The SCS order (MB-31) waits on deck 1 (MB-49).

## Exact next step
1. **41R8 design-out: done.** Run j was CLEAN: two straight PN10-56R-D rings on node B (C12 345°, C14 103°, `harness17.py` `PN10`, `up()`) and the deck-2 notch `tower17.P4_NOTCH`. Posted on MB-44; pcb told.
2. **Tight bends:** P4 1.1 × OD and P2 2.3 × OD, both right at the ring. Add arc points: `up(..., n=6)`. Rule: centre line ≥ 3 × OD.
3. **Docs:**
   - `docs/harnesses.md`: node-B section lines ~110–125, and line 168 (41R8 buying);
   - `docs/harness-crimps/src/harness-crimps.src.md` lines 9, 129–130, 159, 166, then rebuild;
   - `docs/hardware-bom.md`: 41R8 out, PN10 count +2.
4. **MB-48 charger-lead bends at the relay** (P1a 1.0, P1b 1.2 × OD). The relay's tabs face the side wall with 22 mm of room. A flag receptacle (Molex 0190060019) doesn't fix it. Next: re-think the relay orientation, deleting before adding.

## Open threads
- **FIRST on 20 Dec, put the SCS prices back** (vendor prices may be public), in this order:
  1. In `~/private-info`, delete `battery/main-battery/scs-prices` and the v05 SCS CSV; commit, push. The pre-push check refuses a public file that is also there.
  2. Here: `git revert 7e9f7eef`, `git checkout c5140408^ -- versions/v05-scs-lf100/SCS_quote_2026-11-22.csv`, run `bom_v17.py` (total must be 1,903.55), push.
  3. Don't bring back emails, names, order numbers or the postal code. Never rewrite the public history (Chris, MB-51).
- **PCB-36 decided (Chris: "Okay, let's do the stub"):** make P16 / `ant_whip` the Abracon PRO-EX-348 in `tower17.ant_parts`. Ø12 × 28 straight along the bulkhead axis; read the coupling-nut length on Abracon's drawing ⚠️. About CAD 17.43 DigiKey. Keep the 7687 washers. BOM, then re-render the rear view in the MB-50 style (`cad/pcb36_option_a.py` already has it).
- **pcb rev Y:** C12 330, C14 200 (HOLD until the bend pass), C11 340 with 0.1 mm margin: tell pcb if P1b grows.
- **MB-50 labels:** waiting on Chris's pick (recommended: columns, with near text for close-ups). Then replace `place_labels` / `place_badges` in `cad/render_tower17_plain.py` with `cad/label_study/styles.py`. The anchor tolerance is already 0.3 mm.
- **MB-49:** stud height from Chris about 21 Dec, then deck 1 solid.
- **Review leftovers (MB-47/48):**
  relay twist test; outlet lead anchoring ⚠️; clearance WARNING must fail, with a positive control; PE rule prints 2, not 2.5; A2 trunk bend 0.8 × OD; SCS lid re-quote (FH-M4-12); DigiKey cart rebuild.

## Where things are
- **CAD:** `cad/tower17.py`, `bay17.py`, `harness17.py`, `run_tower17.py`, `clearance_v17.py`, `assembly_v17.py`, `export_web17.py`.
- **Checks:** `cad/checks/`.
- **Skills:** `skills/mech-design`, `skills/mech-review`.
- **Private:** `private` (link into the private repo CKalitin/private-info) has the unredacted vendor mail, order details, SCS quote CSV and Klauke STEP. This repo is PUBLIC.

## Rules that bite
- Every build publishes.
- `git pull --no-rebase --no-edit`.
- Heavy jobs go through `heavy-run --alone`.
