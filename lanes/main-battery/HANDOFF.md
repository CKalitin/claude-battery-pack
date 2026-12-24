# Handoff: main-battery (24 Dec 2026, 02:05 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". He sleeps; morning = one list: what to pay, what changed, what is open. He pays nothing until I lift the holds.

**Current answer.** Design final. SendCutSend files: two independent reviews, second one "releasable" (total USD 1,875.74). Tonight's last correction: charger terminals, inlet and C13 plug moved to the maker's drawing (no cut part changes); build order rewritten.

**Exact next step**
1. Export and routing: `heavy-run <scratchpad>/export_route.sh` (runs `run_tower17.py --export`, then `cad/tools17/finish.sh`). LOAD+ route ≤ 128.7 mm; wpairs and toolpaths17 must pass.
2. `SKIP_ROUTE=1 heavy-run --alone bash cad/full_run.sh` (15 to 27 min). Repeat until clean. Commit with the STEP, bom.md, DFM_report.txt.
3. Tell ops, firmware (it holds its jobs for this), tapboard-helium (go-ahead), platform.
4. Send harness one wire table (centre-line lengths, ring angles) for C02, C06, C09 to C16.
5. Reviewer "wires2"; act on safety2 and orders2 (`<scratchpad>/rev2/`).
6. Update and lift MB-31, MB-28, MB-30, MB-32; new issue for the remaining shops (`docs/orders-2026-12-24/`), one for tools he may own; MB-52; morning list.
7. Blender set (`gpu-render`, job folder `<scratchpad>/blend`, light background), antenna views on MB-53.

**Running.** Reviewers main-battery-review-safety, main-battery-review-orders; helper buy-digikey (cart read-back).

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: holds its revision for my table. Chris: Docan's arrival mail unanswered, his call.

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. SendCutSend old lines to remove: MB-31 thread plus v17d_body_half_A, v17d_body_half_B, v17d_mylar_cap, the first chg_bracket. Later: one-evening build plan.
