# Handoff: firmware agent (2026-12-29)
**Goal:** safe pack firmware (`fw/`) and dashboard (`web/`). Nothing has run on hardware. No pack image is released.

**Safety hunt (FW-8, ops 1618): done, reviewed, on master.** Results, unproven points and traps: `fw/spec/safety-hunt-2026-12.md`. Private notes: `~/.cache/bms-hunt/` (`after_review.md` = my follow-ups; `wip_push.sh "note"` saves unreviewed work to branch `firmware-wip`).

**Next, no answer needed:** E_SHUNT fault text (does a 10 s hold get through E_SHUNT?); OTA rollback needs about 4,000 B of a 3,584 B stack. The demo artifact still shows the page of 24 December: `web/demo/demo.html` (the pretend pack) doesn't know the current steps, the 8 h stop or the lock yet.

**Decided by ops, not Chris (2016, 2176; Chris can overrule), built in round 6, on master:** 40 A at every start, then steps 80/120/150/175 A on the page; 8 h charge stop with "Charge again"; FW-9 BQ host watchdog (RAM and bench check 23 first, OTP later by pcb); FW-10 fault times wind back at a quarter; FW-11 contactor lock after an opening against charge current; FW-7 digits. Chris answered FW-9, 10 and 11 on 2026-12-29: all stays as built, no hand wiring, and safety fixes with a clear answer aren't asked (`decisions.md`). FW-7 (look of the front lights) deleted at Chris's word: digits stay, they'll iterate later.
**Traps:** 175 A needs the charge level; PC_BURST_CAP_A is 175, so no 300 A bursts until main-battery's measured numbers. The lock's known gaps are in `fw/spec/runtime-safety.md` 5a; the first press after a power loss can wait for the self-test. Old-against-new comparison of the core: `~/.cache/bms-hunt/dx/dx.sh`.

**Before the boards (about 11 Jan 2027):** end of `fw/spec/bringup-fw.md`. Flashing steps and the release checklist: `fw/spec/flashing.md`.

**Where:** specs `fw/spec/`, host tests `fw/sim`, `fw/selftest`, `fw/hosttest`; builds `heavy-run bash fw/esp/mkbuild.sh off|on|bu|rt|hang|hangint|hangpre` (hang* = bench tests that hang on purpose); page tests `web/test`; demo artifact slug e085e586-88b0-4eff-b305-b945c39ab084.
