Current task: waiting: FW-4 (Chris) sets auto-off; rest needs the bench (checked 2026-12-18 01:20 UTC)
Blockers: none
Idle-ok: all bench-independent firmware work is done and reviewed; waiting on Chris (FW-4) and the bench
Next step: FW-4 answer sets the auto-off limits (then fresh review); everything else needs the bench (README §0)
Last result: B2 review folded: a cell NTC inside the window but not convertible (shorted BQ ~99 °C, open ESP ~3.1 V) now fails B2 (it used to drop out of the spread), st_clear keeps spread "not measured", sim models an open BQ NTC as very cold; test_host 190/0, mutate 163 (same 4 survive), sims green, 3 builds pass
