# Handoff: firmware agent (rewritten 2026-12-24, 23:50 Vancouver)
**Goal:** safe pack firmware (`fw/`) and dashboard (`web/`). Nothing has run on hardware. No pack image is released.

**Safety hunt (FW-8, ops 1618): done, reviewed, on master.** Results, unproven points and traps: `fw/spec/safety-hunt-2026-12.md`. Private notes: `~/.cache/bms-hunt/` (`after_review.md` = my follow-ups; `wip_push.sh "note"` saves unreviewed work to branch `firmware-wip`).

**Next, no answer needed:** the list "Before the pack image" below; E_SHUNT fault text (does a 10 s hold get through E_SHUNT?); OTA rollback needs about 4,000 B of a 3,584 B stack. Demo artifact is current (24 December).

**Decided by ops, not Chris (message 2016, 24 Dec; Chris can overrule):** MB-60 A, MB-61 yes, FW-9 yes (RAM and bench check 23 first, OTP later by pcb), FW-10 wind back, FW-11 (nothing that makes a protection slower: bad shunt frame stays at once, E_RLY back to 50 ms if possible), FW-7 digits. FW-3, FW-6 closed; the others can't be closed by us (unanswered questions). Full build order: `~/.cache/bms-hunt/round6.md`; other follow-ups `after_review.md` there.
**Trap:** the 175 A step needs the charge level in the core, which also unlocks 300 A bursts: lower PC_BURST_CAP_A in the same change. Bursts stay off until main-battery's measured numbers.

**Round 5 (LOAD+ against the sum of the cells, `load_off` per board, 2 s hang images): built, uncommitted in the working tree, saved on `firmware-wip` 71741200.** First review found one MAJOR (falsely low cell), fixed: a cell under 3.00 V or cells and stack over 0.6 V apart end the precharge; closed for 1 s: E_SPI. Second fresh review: `~/.cache/bms-r5b-review/notes.md`. Then commit to master and tell pcb and main-battery.
**Round 6** is built in the worktree `~/.cache/bms-r6a` (detached at 71741200), part 1 = pack core (A, B, C, D, L, N of round6.md), part 2 = bench console, watchdog table, lights (E, F, G, I, J, K, M). Carry round 5 review fixes over.
**Before the boards (about 11 Jan 2027):** end of `fw/spec/bringup-fw.md`. Flashing steps and the release checklist: `fw/spec/flashing.md`.

**Where:** specs `fw/spec/`, host tests `fw/sim`, `fw/selftest`, `fw/hosttest`; builds `heavy-run bash fw/esp/mkbuild.sh off|on|bu|rt|hang|hangint|hangpre` (hang* = bench tests that hang on purpose); page tests `web/test`; demo artifact slug e085e586-88b0-4eff-b305-b945c39ab084.
