Current task: building the dashboard Chris approved. Helpers: real page (web/dashboard/next.html), history storage (own worktree, code done), fresh safety review of website control
Blockers: none (firmware goes first tonight, both heavy-run slots; ops and main-battery wait for the message after the last heavy run)
Next step: fix the review findings, wait for main-battery to finish its --alone check, then ESP builds, mutate_ctl, mutate_webctl, a short re-check by the same reviewer, then commit website control; merge the history branch; swap next.html in; tell ops and main-battery after the last heavy run
Last result: last review of website control: may be committed, 1 minor (rest after a self-test) being fixed as the reviewer tested it; mutate_core 108 of 108; page 201 checks, 0 failures
Idle-ok: last small button fix running in a helper; ESP builds, mutate_ctl and mutate_webctl wait until main-battery ends its --alone check; each wakes me
