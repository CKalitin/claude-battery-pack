Current task: building the dashboard Chris approved. Helpers: real page (web/dashboard/next.html), history storage (own worktree, code done), fresh safety review of website control
Blockers: none (firmware goes first tonight, both heavy-run slots; ops and main-battery wait for the message after the last heavy run)
Next step: fix the review findings, wait for main-battery to finish its --alone check, then ESP builds, mutate_ctl, mutate_webctl, a short re-check by the same reviewer, then commit website control; merge the history branch; swap next.html in; tell ops and main-battery after the last heavy run
Last result: re-check of website control: earlier fixes hold, 1 new major (a long hold with a contact gap can close a pack at rest), rule being simplified; mutate_core 108 of 108 caught
Idle-ok: the button rule is being simplified and two page texts fixed by helpers, mutate_ctl running; each wakes me when it ends
