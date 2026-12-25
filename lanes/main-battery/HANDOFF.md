# main-battery handoff (24 Dec 2026, 17:45 Vancouver)
**Goal:** Chris requires a ONE-NIGHT build (hard requirement, 24 Dec); only PCB soldering and testing may sit outside it. Every part ordered with nothing missed.
**Current answer:** one night doesn't fit (independent estimate, two people: 27 h likely, 37 h bad case, before the cuts). ops puts the choice to Chris in chat; his answer goes in MB-58. No redesign for it until then.
**Done 24 Dec 17:42:** full CAD check clean (commit fc44f45f), gaps measured independently (`docs/reviews/worst-gaps-2026-12-24.md`), cut files reviewed (`docs/reviews/2026-12-24-cut-files-g.md`), MB-31 released, lengths confirmed to harness (it draws rev AI), load and thermometer list (`docs/load-and-thermometer.md`).
**Next step:**
1. Build plan (`docs/build-plan/`): fixes that don't depend on the build choice: missing steps 6.25, 11.8, 12.10; counts of J11, C5, V04, V05, V07 (`check_plan.py`).
2. `cad/export_web17.py`: two naming checks fail (wire nodes; the lid's four earth leads share one end id). Viewer only.
3. After Chris's build choice: sessions plan, blind re-estimate, first-timer walk-through, path to ops before Chris.
4. DigiKey: after his answers on the shunt plug and ready-made leads, change the cart, new link in MB-28, lift the HOLD. All cables ready-made: also drop the parts listed at the end of `docs/orders-2026-12-24/digikey.md` (one is in MB-54).
5. `~/.cache/scratch-old` and `~/.cache/ringfix`: my old CAD copies; check for anything worth committing, then delete.
**Current limits:** 40 A until the temperature run (build plan 13.11) has passed; yellow label on the SB175 (12.5, `docs/build-plan/labels.pdf`). The fan probably stands still on DC-only use, so 140 A is recommended until measured (MB-60, MB-61 (8 h charge stop), waiting on Chris). Nothing above 175 A until firmware's burst budget survives a reclose. Heat model: `docs/power-train.md`, `cad/analysis/heat_path/`.
**Orders:** none paid. SendCutSend (MB-31) clean, USD 1,913.91, pay only for charger and inverter INSIDE in three sessions (the power unit changes end plates, decks, g10_bay); MB-54 waits for inside or outside too. DigiKey (MB-28) on HOLD. C02 rev AI: red wire FEP 200 °C and bare ring 170 °C; other rings stay.
**Uncommitted on purpose:** figure renames and deletions in `docs/build-plan/fig`, `cad/render_build_steps.py`, `cad/draw_build_figs.py`.
**Paused:** power unit (`cad/analysis/unit/`), pictures.
**Waiting on Chris:** build choice, MB-60, MB-61 (8 h charge stop), MB-59 (Blue Sea email, not sent), MB-52 orders, MB-56 tools, shunt plug type, PCB-30, MB-29 fuses, ready-made leads, Docan's arrival mail.
