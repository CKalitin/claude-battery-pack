# Handoff: firmware agent (rewritten 2026-12-24, 21:35 Vancouver)
**Goal:** safe pack firmware (`fw/`) and dashboard (`web/`). Nothing has run on hardware. No pack image is released.

**Safety hunt (FW-8, ops 1618): done, reviewed, on master.** Results, unproven points and traps: `fw/spec/safety-hunt-2026-12.md`. Private notes: `~/.cache/bms-hunt/` (`after_review.md` = my follow-ups; `wip_push.sh "note"` saves unreviewed work to branch `firmware-wip`).

**Next, no answer needed:** the list "Before the pack image" below; E_SHUNT fault text (does a 10 s hold get through E_SHUNT?); OTA rollback needs about 4,000 B of a 3,584 B stack; rebuild the demo artifact.

**Waiting for Chris:** FW-9 (BQ host watchdog; OTP waits for it), FW-10 (timers that restart on one good sample; not built), FW-11 (5 timing changes kept? 2 new?), MB-60 (current limit), MB-61 (8 h charge stop), FW-7 (front lights: fill or digits), FW-6 and FW-3 (review).

**MB-60, nothing built before the answer.** A (main-battery and I recommend it): 40 A at every start until the temperature run is signed off, steps 40/80/120/150 A on the page (password, "are you sure", outputs off, RAM only), no bursts, opens after 2 s; then the highest step passed, 175 A at most. B: PC_CONT_A = 140 (no second cap). C: 175 A. D: 175 A, inverter kept awake. Tests: 157 A held opens after about 30 s, also after 140 A; 157 A 30 s and 0 A 7.7 s for 1 h (time from the constant). **Trap:** the 175 A step needs the charge level in the core (allowed from 20 %, cells ≥ 0 °C), which also unlocks 300 A bursts: lower PC_BURST_CAP_A in the same change.
**300 A bursts** (Chris, MB-21) stay off until main-battery's measured numbers; one reference = cap, smaller burst instead.
**With the charge level:** continuous limit = lower of the signed-off limit and EVE's table 12 (`docs/power-train.md`, straight lines, coldest and warmest sensor; floor at the 5 % row proposed), page shows and warns. Asked through MB-60.
**MB-61, 8 h charge stop:** counts charging hours only, a press on the page allows the next charge; build only on a yes.

**Before the pack image (pcb 1887):** compare LOAD+ with the sum of the cells, not 0x34; PACK offset per board (bench check 30, ± 0.5 V, stored in the ESP32); limits stay. Tests at TI's tolerance ends.
**Before the boards (about 11 Jan 2027):** end of `fw/spec/bringup-fw.md`; for ops (1641): chip and USB ID, files and offsets, manual bootloader, release checklist.

**Where:** specs `fw/spec/`, host tests `fw/sim`, `fw/selftest`, `fw/hosttest`; builds `heavy-run bash fw/esp/mkbuild.sh off|on|bu|rt|hang|hangint|hangpre` (hang* = bench tests that hang on purpose); page tests `web/test`; demo artifact slug e085e586-88b0-4eff-b305-b945c39ab084.
