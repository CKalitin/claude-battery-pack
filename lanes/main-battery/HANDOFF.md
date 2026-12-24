# Handoff: main-battery (24 Dec 2026, 03:50 Vancouver)

**Goal.** Claude battery pack v17 option D, ready to order. Chris, 24 Dec: "completely orderable and will have no issues nothing missed"; then "really beautiful set of blender renders … only after you finish everything else". Morning = one list: what to pay, what changed, what is open.

**Current answer.** Design final; full check CLEAN 04:26 (commit cb1cccc8) after the last model review made me trim four cut files: deck1, g10_bay, bus_A, chg_bracket. RELEASED 04:27: MB-28 DigiKey CAD 973.96, MB-30 McMaster USD 134.65, MB-32 Bolt Depot USD 41.79, MB-54 four small shops, MB-55 local shops. STILL ON HOLD: MB-31 SendCutSend and the summary MB-52.

**Exact next step**
1. final-mech re-measures the four files (its message, and the end of `<scratchpad>/rev2/final_mech.md`). The new v17f files are in the SendCutSend cart beside the old ones (26 lines, 2,199.04). On PASS remove exactly v17e_chg_bracket, v17d_g10_bay, v17d_deck1, v17d_bus_A; read back 22 lines and USD 1,874.49; never check out.
2. Then post `<scratchpad>/post/mb31_final.md` on MB-31 with title, summary and state review, tell ops, and shut final-mech down.
3. Post `mb52.md` and `morning.md` (same folder) on MB-52: pay, changed, open (did MB-29's three fuses arrive; factory cables on PCB-30 not ordered, prices by 29 Dec; optional plug 6325G1; cutoffs Bolt Depot 10:00, DigiKey 11:00; Docan's arrival mail). Add to MB-56: thermometer with two wire probes.
4. Blender set in `<scratchpad>/blend`: copy the NEW STLs in (deck 1, bay plate, bars, brackets, studs changed), look at the drafts (`<scratchpad>/draft.log`), fix, then 2400 px and 96 samples with `gpu-render --timeout 55 -- -P scene.py -- VIEWS`, not under heavy-run. Post to MB-52, antenna views to MB-53, and MB-39.
If anything is late at 08:30, message ops.

**Waiting on others.** pcb: flex ships about 28 Dec, BMS about 8 Jan. harness: rev AH released, no cable changes from the last review (told 04:28). ops: closes OPS-4 (duplicate of MB-55).

**Rules easy to forget.** This repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. No DigiKey stock counts.

**Where.** Scratchpad `/tmp/claude-1001/s/865490562701/scratchpad`. Later: one-evening build plan.
