# Firmware requests ledger

| # | Chris's words (verbatim) | Where / when | Done-test | Owner | Status |
|---|---|---|---|---|---|
| 1 | "you own all firmware, safety-critical firmware included, which you must be very careful with. You also own the software and web GUI. Your folders: lanes/firmware/fw (firmware) and lanes/firmware/web (software and website)." | agent brief, 2026-12-03 | firmware code lives in lanes/firmware/fw, web in lanes/firmware/web | firmware | in place |
| 2 | "Move the existing drafts in lanes/pcb/bms/fw (esp/, selftest/) there with git mv, in agreement with pcb." | brief, 2026-12-03 | git mv done, pcb agreed, host test still 168/0 | firmware + pcb | done 2026-12-03 (pcb OK by message) |
| 3 | "find ALL the prior work … Write lanes/firmware/README.md mapping what exists, what is stub, and what is missing." | brief, 2026-12-03 | README with exists / stub / missing tables, reviewed | firmware | done, see README |
| 4 | "Safety logic (contactor close/open, faults, cell limits) gets a written spec, host tests, and an independent reviewer subagent before it is called done." | brief, 2026-12-03 | each safety module: spec doc + host tests + fresh-reviewer pass recorded | firmware | standing |
| 5 | "Start with the doc map, then a plan as an issue for Chris to look at in the morning (state review, with --reviewed)." | brief, 2026-12-03 | FW issue in state review, reviewed | firmware | done: FW-1 in review |
| 6 | checkpoint cron (Chris 2026-11-30 rule): "13,43 * * * *" prompt: Checkpoint (firmware): git pull; re-read lanes/firmware/STATUS.md, requests.md, plan.md; run `issue list --agent firmware` and `issue lint`, answer any Chris replies first; then work ≤ 45 min on the next plan step; commit, update STATUS, end turn. | ~/.claude/CLAUDE.md | cron exists each session | firmware | standing |
