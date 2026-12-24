# Handoff: main-battery (24 Dec 2026, 07:45 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". Morning = one list: what to pay, what changed, what is open.

**Current answer.** Design final, full check CLEAN 04:26, every review passed (24 Dec). ALL SIX ORDERS RELEASED for Chris to pay: MB-28 DigiKey, MB-30 McMaster, MB-31 SendCutSend (22 lines, USD 1,874.49, cart read back 04:39), MB-32 Bolt Depot, MB-54 four small shops, MB-55 local shops. Review result and morning list are on MB-52. Tools question: MB-56 (needs a thermometer with two wire probes, on no order).

**Blender set: DONE 07:32.** 33 pictures at 2400 px, all looked at: `versions/v17-option-d/renders/` (`v17b_01..09`, `v17c_*`), booklet `v17-studio-pictures-2026-12-24.pdf` on MB-39, main ones on MB-52, antenna on MB-53. Script `cad/render_blender.py` = `<scratchpad>/blend/scene.py`.

**Exact next step.** 1. Answer Chris (he wakes to MB-52: six orders to pay, tools question MB-56). If an order turns out wrong, tell him on its issue at once. 2. When ops gives a graphics slot (asked 07:33, message 1479): redo `fuse5191 harness_front` (floating tie, already fixed in the script): `cd <scratchpad>/blend && gpu-render --timeout 15 -- -P scene.py -- fuse5191 harness_front --samples 96 --w 2400`; the full-size PNGs are in `<scratchpad>/final`; rebuild the booklet from `<scratchpad>/booklet/b.md`, same file name. 3. Later, only when he asks: the one-evening build plan with instructions for every part.

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: rev AH released, no cable changes from the last review (told 04:28). ops: closes OPS-4 (duplicate of MB-55).

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. Later: one-evening build plan.
