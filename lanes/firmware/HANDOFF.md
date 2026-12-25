# Handoff: firmware agent (rewritten 2026-12-24, 16:20 Vancouver)
**Goal:** safe pack firmware (`fw/`) and dashboard (`web/`). Nothing has run on hardware. No pack image is released.

**Now: safety hunt, issue FW-8** (ordered by ops, message 1618). Hunt 1 (Fable, 21:26-21:47 UTC) and 2 (Opus) done: 2 high, 8 medium, 13 low. Notes: `~/.cache/bms-hunt/`.
- Not reviewed, saved on branch `firmware-wip` (snapshot script `~/.cache/bms-hunt/wip_push.sh "note"`; after a disk loss: `git checkout origin/firmware-wip -- lanes/firmware`): fixes for both hunts (crash path, shunt echo, CONFIG_UPDATE, torn reads, relay wait, shutdown edges, burst budget; bring-up console, auto-off, /status, page) and `fw/hosttest/` (real ESP files on the host, mutants).
- Next: findings fixed, re-review of bring-up, all tests, builds, commit, push. Then:
  - ops: findings, tests, fixes, unproven, Fable times. pcb: console confirmed, `crash` commands, pin time limit after a crash. main-battery: opening-time test steps.
- Pack firmware done (276 scenarios, 7 builds), short review of its last changes running. Console v2: 1 blocker (output stays on if the first tick after switch-on drops it), 4 minors, being fixed (agent af69a4b225eddd819; findings `~/.cache/bms-hunt/review_bu2.md`). Follow-ups: `~/.cache/bms-hunt/after_review.md`.

**Waiting for Chris:** FW-9 (BQ host watchdog; OTP waits for it), FW-10 (timers that restart on one good sample; not built), FW-11 (5 timing changes kept? 2 new?), MB-60 (current limit), MB-61 (8 h charge stop), FW-7 (front lights: fill or digits), FW-6 and FW-3 (review).

**MB-60, nothing built before the answer.** A (main-battery and I recommend it): 40 A at every start until the temperature run is signed off, steps 40/80/120/150 A on the page (password, "are you sure", outputs off, RAM only), no bursts, opens after 2 s; then the highest step passed, 175 A at most. B: PC_CONT_A = 140 (no second cap). C: 175 A. D: 175 A, inverter kept awake. Tests: 157 A held opens after about 30 s, also after 140 A; 157 A 30 s and 0 A 7.7 s for 1 h (time from the constant). **Trap:** the 175 A step needs the charge level in the core (allowed from 20 %, cells ≥ 0 °C), which also unlocks 300 A bursts: lower PC_BURST_CAP_A in the same change.
**300 A bursts** (Chris, MB-21) stay off until main-battery's measured numbers; one reference = cap, smaller burst instead.
**With the charge level:** continuous limit = lower of the signed-off limit and EVE's table 12 (`docs/power-train.md`, straight lines, coldest and warmest sensor; floor at the 5 % row proposed), page shows and warns. Asked through MB-60.
**MB-61, 8 h charge stop:** counts charging hours only, a press on the page allows the next charge; build only on a yes.

**Before the pack image (pcb 1887):** compare LOAD+ with the sum of the cells, not 0x34; PACK offset per board (bench check 30, ± 0.5 V, stored in the ESP32); limits stay. Tests at TI's tolerance ends.
**Before the boards (about 11 Jan 2027):** end of `fw/spec/bringup-fw.md`; for ops (1641): chip and USB ID, files and offsets, manual bootloader, release checklist.

**Where:** specs `fw/spec/`, host tests `fw/sim`, `fw/selftest`, `fw/hosttest`; builds `heavy-run bash fw/esp/mkbuild.sh off|on|bu|rt`; page tests `web/test`; demo artifact slug e085e586-88b0-4eff-b305-b945c39ab084.
