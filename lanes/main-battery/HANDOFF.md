# main-battery handoff (24 Dec 2026, 17:16 Vancouver)
**Goal:** Chris requires a ONE-NIGHT build (hard requirement, 24 Dec); only PCB soldering and testing may sit outside it. Every part ordered with nothing missed.
**Current answer:** one night doesn't fit (independent estimate, two people: 27 h likely, 37 h bad case, before the cuts). ops puts the choice to Chris in chat; his answer goes in MB-58. No redesign for it until then.
**Next step (ops 1758, 1767, 1775), in this order:**
1. Full check of 16:22 found one model clash (C02 ring, the real part clears) and one missing exemption (two lid earth leads). Both fixed in a copy, `~/.cache/ringfix/cad`, rerun logs `~/renders/ringfix.*`. Clean: make the same edits in `cad/harness17.py` `bare_ring()` and `cad/clearance_v17.py`, commit outputs, `harness17_paths.json`, `harness17_ties.json`; confirm the four lid lengths and C02's route to harness (it then draws rev AI).
2. Independent gap measurement: passed (`docs/reviews/worst-gaps-2026-12-24.md`). Fresh review of the eight changed cut files is running (`docs/reviews/2026-12-24-cut-files-g.md`).
3. SendCutSend cart is up to date: 23 lines, USD 1,913.91, not paid. Both checks clean: lift the hold on MB-31, fix MB-52's list, tell ops.
**After that (ops 1785, low priority):** cheapest load and thermometer for the temperature run: borrow (UBC Solar, UBC labs), rent, buy; CAD prices and the current each reaches. No messages to anyone, nothing in a cart. Then build-plan order fixes in sections 11 and 12, blind re-estimate, first-timer walk-through, path to ops before Chris.
**Current limits:** 40 A until the temperature run (build plan 13.11) has passed; yellow label on the SB175 (12.5, `docs/build-plan/labels.pdf`). The fan probably stands still on DC-only use, so 140 A is recommended until measured (MB-60, MB-61 (8 h charge stop), waiting on Chris). Nothing above 175 A until firmware's burst budget survives a reclose. Heat model: `docs/power-train.md`, `cad/analysis/heat_path/`.
**Orders:** none paid. SendCutSend (MB-31) on HOLD. C02 rev AI: red wire FEP 200 °C and bare ring 170 °C; other rings stay.
**Uncommitted on purpose:** figure renames and deletions, `cad/render_build_steps.py`, version outputs from the old run (DXFs, STEP, bom, clearance, assembly check): the full run replaces them.
**Paused:** power unit (`cad/analysis/unit/`), pictures.
**Waiting on Chris:** build choice, MB-60, MB-61 (8 h charge stop), MB-59 (Blue Sea email, not sent), MB-52 orders, MB-56 tools, shunt plug type, PCB-30, MB-29 fuses, ready-made leads, Docan's arrival mail.
