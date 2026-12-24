# Handoff: main-battery (24 Dec 2026, 03:50 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". Morning = one list: what to pay, what changed, what is open.

**Current answer.** Design final and the full check is CLEAN (round 3, 03:43, commit eddf4627). ALL ORDERS ON HOLD until three fresh Opus reviews of that model pass: `<scratchpad>/rev2/final_{mech,build,orders}.md`. Then retitle, post and set to review: MB-31 SendCutSend USD 1,875.74 (cart tidied, 22 lines; post `<scratchpad>/post/mb31_final.md`), MB-28 DigiKey CAD 973.96 (earth wire now 9 ft), MB-30 McMaster USD 134.65, MB-32 Bolt Depot USD 41.79, MB-54 four small shops, MB-55 local shops, MB-52 the design review. Tell ops the three verdicts; if one is late at 08:30, message ops. Tools question open: MB-56.

**Exact next step**
1. Read `<scratchpad>/rev2/final_orders.md` (last fresh parts-to-orders check). Anything wrong with a posted order: say so on that issue at once.
2. Blender set in `<scratchpad>/blend` (final model copied in): draft log `<scratchpad>/draft.log`; look at every view, fix, then 2400 px and 96 samples with `gpu-render --timeout 55 -- -P scene.py -- VIEWS`, not under heavy-run. Post to MB-52, antenna views to MB-53, and MB-39.
3. Done: README and harnesses.md fixes from final-build and harness. final-build re-checked them; its 3 new points and pcb's J1 rule (J1 out before the Z-strap goes back) are in too. When final-mech is in: message harness either way ("no cable changes", or what moved), ops too.
3a. Build text: a FRESH Opus reviewer (main-battery-build-reader, report rev2/build_reader.md) reads the corrected README before Chris is told the build guide is ready (ops 1453).
3b. harness says when its two sheet reviewers are done; until then Chris cuts no cable (MB-44).
4. Morning list: pay, changed, open (did MB-29's three fuses arrive; factory cables on PCB-30 not ordered, prices by 29 Dec; optional plug 6325G1; cutoffs DigiKey 11:00, Bolt Depot 10:00; two cables 3 to 5 mm past the footprint; Docan's arrival mail).

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: releasing rev AH. ops: closes OPS-4 (duplicate of MB-55).

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. Later: one-evening build plan.
- **Release after final-mech passes:** `scratchpad/post/release.sh "<verdict>"` (six orders), then post `mb52.md` and `morning.md` on MB-52.
