Current task: building the dashboard Chris approved. Helpers: real page (web/dashboard/next.html), history storage (own worktree, code done), fresh safety review of website control
Blockers: none (firmware goes first tonight, both heavy-run slots; ops and main-battery wait for the message after the last heavy run)
Next step: collect mutation results and the review, then commit website control; merge the history branch (worktree-agent-af45450ba28d589a5, conflict in main.c core_tick) after its ESP build and mutants; swap in the page; tell main-battery and ops when the heavy runs are done
Last result: button fix N1/N2 done, light host tests 0 failures; history storage done, 235 checks 0 failures; mutants and ESP builds of both still running or queued
