# Handoff: main-battery (24 Dec 2026, 03:50 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". Morning = one list: what to pay, what changed, what is open.

**Current answer.** Design final, full check CLEAN 04:26, every review passed (24 Dec). ALL SIX ORDERS RELEASED for Chris to pay: MB-28 DigiKey, MB-30 McMaster, MB-31 SendCutSend (22 lines, USD 1,874.49, cart read back 04:39), MB-32 Bolt Depot, MB-54 four small shops, MB-55 local shops. Review result and morning list are on MB-52. Tools question: MB-56 (needs a thermometer with two wire probes, on no order).

**Exact next step: the Blender set** (Chris asked for it last night, after everything else)
1. Folder `<scratchpad>/blend`, already holding the FINAL STLs. The draft job (sent 03:44, 36 views, older model, fine for composition) logs to `<scratchpad>/draft.log`; pictures land in `<scratchpad>/blend/out_tower17/img_blender`.
2. Look at every draft: cable colours (w_a1_ac_rib, w_a2_fg/l/n, outlet lugs, new ties), framing, hidden parts. Fix `scene.py`, and copy it back to `cad/render_blender.py`.
3. Finals: `cd <scratchpad>/blend && gpu-render --timeout 25 -- -P scene.py -- VIEWS --samples 96 --w 2400`, in the background, not under heavy-run, about 2:40 a picture. ops: card memory is only sure until 07:40 (Chris's voice typing), so jobs of 20 minutes or less (7 views), most important first; after 07:40 only if ops says go. Look at each one.
4. Post to MB-52, antenna views to MB-53, the full set to MB-39.
If an order turns out wrong, tell Chris on its issue at once.

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: rev AH released, no cable changes from the last review (told 04:28). ops: closes OPS-4 (duplicate of MB-55).

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. Later: one-evening build plan.
