Current task: building the dashboard Chris approved. Helpers: real page (web/dashboard/next.html), history storage (own worktree, code done), fresh safety review of website control
Blockers: none (firmware goes first tonight, both heavy-run slots; ops and main-battery wait for the message after the last heavy run)
Next step: collect mutation results and the review, then commit website control; merge the history branch (worktree-agent-af45450ba28d589a5, conflict in main.c core_tick) after its ESP build and mutants; swap in the page; tell main-battery and ops when the heavy runs are done
Last result: mutate_webctl 95 of 95 caught, mutate_ctl 106 of 108 (two missing test timings, being added); mutate_hist, ESP builds and mutate_core running or queued
