# main-battery handoff (24 Dec 2026, 08:35 UTC, rewritten)
**Goal:** the Claude battery pack, v17 option D, checked until it can be ordered with nothing missed. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** the 23 cut files are final (`cad/foldcheck17.py` passes) and in the SendCutSend cart. Fuses swapped: 50 A inverter fuse on the INNER 2151 stud, 30 A charger fuse on the outer. New lead arcs are in `cad/harness17_arcs.json` but not yet routed: `harness17_paths.json` is stale.

## Waiting for
**ops' go-ahead** before ANY heavy job (Chris: firmware and brass-cylinder first; then a platform voice test). Then:
1. `heavy-run bash cad/tools17/finish.sh` (it uses my scratchpad path; adapt after a restart). LOAD+ wire (C02 pin 4) must stay <= 147 mm; `toolpaths17.py` must say PASS.
2. `heavy-run --alone` with `SKIP_ROUTE=1 bash cad/full_run.sh`; fix; repeat until clean; commit with the STEP file.
3. Tell ops, firmware, platform, and tapboard-helium (their go-ahead for renders comes from me).
4. Second round of fresh Opus reviewers (cut files, build order, safety, orders, wires); reviews to `docs/reviews/` without private data.
5. Lift the holds: MB-28, MB-30, MB-31, MB-32, MB-44, MB-48; update MB-52.
6. Blender set last: `gpu-render`, light background unless labelled; antenna renders to MB-53.
7. Morning list for Chris: what to pay, what changed, what is open.

## Orders (never pay)
- **SCS, MB-31:** subtotal reads USD 3,706.28; after removing 21 old lines it must read **USD 1,875.74**. The 21: the 17 listed in MB-31 post #28, plus v17d_body_half_A (174.79), v17d_body_half_B (157.33), v17d_mylar_cap (18.01), chg_bracket without v17e (2, 16.26).
- DigiKey MB-28 (helper buy-digikey), McMaster MB-30, Bolt Depot MB-32 (helper buy-others). New issues to open: main parts without an order (charger, relay, fuse blocks, rods, torque drivers), and tools (does Chris own a 12 V 10 A supply, an insulation tester?).
- Wall cord, antenna, contactor, SB175 housing are on the DigiKey order.

## Facts
- Cells 291.4 mm in total; slots stay; no more measurements from Chris.
- C13: inner stud at 147 and 203 deg. C11: outer stud, 240 deg. C14: node B 110 deg and M4 thread at (-45.5, -66.5), ring PN10-8R-L, -16 deg. Slot at y -27.
- Final wire table (centreline lengths, ring angles) goes to harness after routing.
- Torque: T1 Multicomp 0.1-1.2, T3 1-6 N·m; module rods = running torque + 1.0.
- Review leftovers: relay twist test, A2 bend, stack-tolerance and G10-fit checks, bond-test current consistency.

This repo is PUBLIC: private details only in `~/private-info/battery/`. Never rewrite its history.
