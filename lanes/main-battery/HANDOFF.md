# Handoff: main-battery (24 Dec 2026, 03:18 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". He sleeps; morning = one list: what to pay, what changed, what is open. He pays nothing until I lift the holds.

**Current answer.** Design final. SendCutSend files: two independent reviews, second one "releasable" (total USD 1,875.74). Tonight's last correction: charger terminals, inlet and C13 plug moved to the maker's drawing (no cut part changes); build order rewritten.

**Ring correction: done and committed.** PN18 rings and 18 AWG wire at real size, all leads re-routed; routes in `docs/harnesses.md` §3b, sent to harness (it releases sheets only when I confirm the clean round).

**Exact next step**
1. Round 2 of `SKIP_ROUTE=1 heavy-run --alone bash cad/full_run.sh` started 03:16 (round 1: 10 overlaps and the rear chassis ring in the fan's way, all fixed; cables now lofted); verdict `~/renders/full_run.log.summary`. Fix, repeat until clean. Then commit the STEP, bom.md, DFM_report.txt, ties; README checks table.
2. Tell ops, firmware, tapboard-helium, platform (round over) and harness (release).
3. (Done: wiring review applied.) Tell harness: F2 46°, PE BF 72, chassis lead 370, C03 ring toward −y with 90 mm route and 140 cut.
4. Post the orders from `<scratchpad>/post/`: mb31 (with mb31_table), mb28, mb30, mb32 on their issues; new issues main_parts, local_shops, tools_ask.sh (needs --reviewed), mb52. Lift holds, retitle, summaries. Close MB-33 (old fallback cart) and MB-24.
5. Blender set: refresh `<scratchpad>/blend` from the final export first; `gpu-render -- -P scene.py -- VIEWS`, not under heavy-run; antenna views on MB-53.
6. Morning list: pay, changed, open (incl. did the three fuses of MB-29 arrive; vendor cables on PCB-30 not ordered).

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: holds its revision for my table. Chris: Docan's arrival mail unanswered, his call.

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. SendCutSend old lines to remove: MB-31 thread plus v17d_body_half_A, v17d_body_half_B, v17d_mylar_cap, the first chg_bracket. Later: one-evening build plan.
