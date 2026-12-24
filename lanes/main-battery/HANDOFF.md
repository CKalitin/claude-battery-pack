# main-battery handoff (24 Dec 2026, 16:12 Vancouver)
**Goal:** Chris requires a ONE-NIGHT build (hard requirement, 24 Dec); only PCB soldering and testing may sit outside it. Every part ordered with nothing missed.
**Current answer:** one night doesn't fit (independent estimate, two people: 27 h likely, 37 h bad case, before the cuts). ops puts the choice to Chris in chat; his answer goes in MB-58. No redesign for it until then.
**Next step (ops 1758, 1767, 1775), in this order:**
1. Lid earth stud: merged 16:12 (`dc6b2fde`), harness told. C02's bare ring is in `harness17.py`; `~/renders/route1.log` is its export and reroute: check the wire (length to harness, ring clearances), commit `harness17_paths.json`. A helper rewrites the build-plan text for the lid joint (uncommitted).
2. Fresh opus reviewer measures the worst gaps from the final CAD (floors 3 / 7 / 2 mm, exact numbers). The author doesn't clear it. C02's red ring becomes a bare TE 34114 (rev AI): measure its barrel as bare metal, 15.8 mm from the hole centre, 11.9 mm wide tongue; route w_h2_bplus_a for it.
3. One full check: `SKIP_ROUTE=1 heavy-run --alone bash cad/full_run.sh` in the background, log `~/renders/full_run.log`.
4. New DXFs and live SendCutSend price under USD 2,000 (never click CONTINUE); `bom_v17.py`, `bom.md`, README step 00. Lift the hold on MB-31, fix MB-52's list, tell ops it's clean with the price.
**After that (ops 1785, low priority):** cheapest load and thermometer for the temperature run: borrow (UBC Solar, UBC labs), rent, buy; CAD prices and the current each reaches. No messages to anyone, nothing in a cart. Then build-plan order fixes in sections 11 and 12, blind re-estimate, first-timer walk-through, path to ops before Chris.
**Current limits:** 40 A until the temperature run (build plan 13.11) has passed; yellow label on the SB175 (12.5, `docs/build-plan/labels.pdf`). The fan probably stands still on DC-only use, so 140 A is recommended until measured (MB-60, waiting on Chris). Nothing above 175 A until firmware's burst budget survives a reclose. Heat model: `docs/power-train.md`, `cad/analysis/heat_path/`.
**Orders:** none paid. SendCutSend (MB-31) on HOLD. C02 rev AI: red wire FEP 200 °C and bare ring 170 °C; other rings stay.
**Uncommitted on purpose:** figure renames and deletions, `cad/render_build_steps.py`, version outputs from the old run (DXFs, STEP, bom, clearance, assembly check): the full run replaces them.
**Paused:** power unit (`cad/analysis/unit/`), pictures.
**Waiting on Chris:** build choice, MB-60, MB-59 (Blue Sea email, not sent), MB-52 orders, MB-56 tools, shunt plug type, PCB-30, MB-29 fuses, ready-made leads, Docan's arrival mail.
