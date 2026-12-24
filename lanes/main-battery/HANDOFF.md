# Handoff: main-battery (24 Dec 2026, 11:15 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". Morning = one list: what to pay, what changed, what is open.

**Current answer.** Design final. 24 Dec 11:02 Chris chose on MB-57: "Option A, dots gap filled": front plate = 618 round holes, no charge slot; hole (32,1) has no LED. Model, features17, docs and the SendCutSend cart changed (v17g_plate_front, 22 lines, USD 1,878.26, read back 11:09). Model plate = uploaded file; other 22 cut files unchanged. Full check CLEAN 11:19. Orders for Chris to pay: MB-28 DigiKey, MB-30 McMaster, MB-31 SendCutSend, MB-32 Bolt Depot, MB-54 small shops, MB-55 local. List on MB-52. Tools question: MB-56 (needs a thermometer with two wire probes, on no order).

**Blender set: DONE 08:06, shows the OLD charge slot and a half-lit light pattern**; redraw only the front views, with ops' go-ahead for the card (five redone: a loose tie in the lid-off views). 33 pictures at 2400 px, all looked at: `versions/v17-option-d/renders/` (`v17b_01..09`, `v17c_*`), booklet `v17-studio-pictures-2026-12-24.pdf` on MB-39, main ones on MB-52, antenna on MB-53. Script `cad/render_blender.py`; full-size PNGs in `<scratchpad>/final`, booklet rebuilt by `<scratchpad>/booklet.sh`.

**Exact next step.** 1. Answer Chris (he wakes to MB-52: six orders to pay, tools question MB-56). If an order turns out wrong, tell him on its issue at once. 2. Later, only when he asks: the one-evening build plan with instructions for every part.

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: rev AH released, no cable changes from the last review (told 04:28). ops: closes OPS-4 (duplicate of MB-55).

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. Later: one-evening build plan.
