# main-battery handoff (29 Dec 2026, 01:51 Vancouver)
**Goal:** Chris requires a ONE-NIGHT build (hard requirement, 24 Dec); only PCB soldering and testing may sit outside it. Every part ordered with nothing missed.
**Current answer:** NOT met. Best order found: `docs/build-plan/one-night/evening/order.md`. Hand-work estimates, nothing timed: evening 8.5 h likely, 13.9 h bad to first power (9.6 / 16.0 h to the end), after 18.2 h of prep if every lead is bought, 24.6 h if Chris makes eight (`prep.md`). Board work is separate, 26 h. Charger and inverter stay INSIDE (Chris, 24 Dec 21:34; never offer a fixed requirement as a trade).
**Proven in CAD, 24 Dec 23:10:** full check CLEAN (`~/renders/full_run.log`) and evening order PASS (`cad/assembly_evening.py`, `~/renders/evening/assembly-evening-2.txt`). Two cuts changed for it: slot 8.6 x 9.8 in `bus_pack_neg`, window edge y 11 in `deck1`; reviewed (`docs/reviews/2026-12-24-cut-files-j.md`), in the cart as v17k_bus_pack_neg and v17j_deck1.
**Next step:** wait for Chris's answer on the build time. ops is asking him; don't ask separately. Then:
1. If the order stands: ops releases the orders (never this lane). Add 3/8 inch extension of 75 mm or more, M4 threaded rod for the guide pins, magnet on a stick and two ribbons to MB-55.
2. Rewrite build plan sections 10 to 12 (and 14.12) to `order.md`; blind re-estimate; first-timer walk-through; path to ops before Chris.
3. If the design changes: start from `docs/build-plan/one-night/ranked-changes.md` and `prep.md`.
**Orders:** none paid, ALL SIX ON HOLD: MB-28 DigiKey, MB-30 McMaster, MB-31 SendCutSend (23 lines, USD 1,913.99), MB-32 Bolt Depot, MB-54, MB-55; overview MB-52.
**Current limits:** 40 A until the temperature run (build plan 13.11), then 80, 120, 150 A in steps, 175 A at most; 8 h charge stop. Decided by ops, not Chris. Heat model: `docs/power-train.md`. Blue Sea isn't asked for a limit (Chris, MB-59, 29 Dec); 85 °C on the 5191's plastic stays our guess.
**Open threads:** firmware still builds `shunt rate`, `bq hwd`, second OTP image, two pack images (marks 7.3 / 7.4). C02 rev AI: red wire FEP 200 °C and bare ring 170 °C; other rings stay. Whether a stud cap pushes on over the Mylar sheet: try one in prep.
**Uncommitted on purpose:** figure renames and deletions in `docs/build-plan/fig`, `cad/render_build_steps.py`, `cad/draw_build_figs.py`. Pictures are paused.
**Decided 29 Dec (`decisions.md`):** no scope and no scope tests (MB-56), 5 A supply, no insulation tester. Plan 7.31a, 7.32, 7.39a rewritten as yes/no checks. firmware made its waits longer (2816). Open at firmware: a transistor test before every close. Relay K1101 stays EE2-5TNUH-L, soldered with an iron (plan 7.6 rewritten; cart has 3).
**Cables:** PCBWay and NextPCB asked to price all 16 ready-made (PCB-30). DigiKey lines for C03, C10 to C15, C17 stay in the cart, unpaid, until Chris accepts a price.
**Waiting on Chris:** the build time, MB-29 fuses, Docan's arrival mail.
