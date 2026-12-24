Current task: building the dashboard Chris approved. Helpers: real page (web/dashboard/next.html), history storage (own worktree, code done), fresh safety review of website control
Blockers: none (firmware goes first tonight, both heavy-run slots; ops and main-battery wait for the message after the last heavy run)
Next step: commit website control after the two added test timings, the ESP builds, mutate_core and the review; merge the history branch after its mutants and ESP build; port the last page tests and swap next.html in; tell ops and main-battery after the last heavy run
Last result: mutate_webctl 95 of 95 caught, mutate_ctl 106 of 108 (two missing test timings, being added); mutate_hist, ESP builds and mutate_core running or queued
