# Safety hunt, 24 December 2026 (issue FW-8)

**Result:** no critical finding, 2 high. Everything found is fixed, and Chris has settled the open questions (below). **Nothing has run on hardware.** No pack image is released.

Method: two readers who had never seen the code, one after the other; for each finding a failing host test, then the smallest fix; then new tests that run the real ESP32 files against a model board (`fw/hosttest/`); then fresh reviewers.

## Findings

| Severity | What was wrong | Now | Status |
|---|---|---|---|
| High (H1) | After a crash or hang the pins stayed on until the restart | `safe_off.c` drops GV14, precharge and charger relay before panic, watchdog and restart | fixed; opening time unmeasured |
| High (console) | Bring-up console: `bq id` cleared the reset flag, so a simulator proof survived a swap to real cells and `out gv14` closed without precharge | proof ends with every BQ reset or lost reading; `out gv14` also needs LOAD+ within 1 V of B+ | fixed |
| Medium (M1) | About 25 days without a switching event disabled four stuck-contactor checks for the next 25 | the elapsed time stops at its highest value instead of turning negative (`st_ms_since`) | fixed |
| Medium (M2) | An echo of our own shunt request read as 0 A | echo refused | fixed; a frozen frame that isn't the echo stays undetected (bench check 32) |
| Medium (M3) | BQ stuck in CONFIG_UPDATE repeats old readings | treated as a lost BQ | fixed |
| Medium | One good sample restarts several safety timers | a good sample takes back a quarter of its length | fixed (round 6) |
| Medium | Welded contacts with a small load: pack slept before the warning | auto-off waits for the 15 min check | fixed; settled, FW-11 |
| Medium | Stuck charger relay: opening took up to 10 s | 0.07 s | fixed; settled, FW-11 |
| Medium | Page said "pass", "stopped" or "open" with a live output | wording follows LOAD+; always "commanded open" | fixed |
| Medium | Shorted button wire: repeated SHUTDOWN commands could wake the BQ again | one command, never with the button pressed | fixed; settled, FW-11 |
| Low | 13 small ones (torn 16-bit reads, burst budget forgotten at a restart, and others) | see git history | fixed |

**Found by the new host tests:** false E_OTP on 2 of 50 start phases; G3 read its pins too early, so by the TRM every healthy board would have failed; the K1101 inverter never came on again; E_X2 switched off about 1 s late; order of I1r and REG2; two log writes in one pass could restart the chip, also while switching off.

**Found by the reviewers:** a bring-up output dropped in the first pass after switch-on stayed on for up to 5 s, and with `inv` without limit (fixed: pins low in every pass with no output on); bench and hang images could have been signed for Wi-Fi updates (`sign_fw.sh` now refuses them); a test command that hid failures.

## Settled

FW-9, FW-10 and FW-11: answered by Chris on 2026-12-29, everything stays as built (`lanes/firmware/decisions.md`). The current limit (MB-60) and the 8 h charge stop (MB-61) were decided by ops on 2026-12-24 and are built.

## Not proven

- Real opening time after a crash, hang or blocked interrupts (bench check 9; limits 1 ms, 1.0 s, 0.3 s). Not covered at all: a debugger halt, and a hang that still feeds the watchdog.
- The battery chip's real timing, shunt reads at 100/s, the LOAD+ reading error. LOAD+ must be compared with the sum of the cells before the pack image.
- The race between the web server on one CPU and a close on the other can't be shown on the host.
- The list of removed protections is chosen by hand, so "all caught" isn't proof that no test is missing.

## Traps, and the rule each made

- A pipe after a test command hides its exit code: `make check` has no pipes.
- A removal run with an old test program reports false survivors: `mutate_glue.py` builds it first and stops if a variant runs no scenario.
- `vTaskDelay(pdMS_TO_TICKS(1))` is 0 ticks at 100 Hz: use a busy wait or at least 2 ticks.
- A reader of its own code misses its own assumptions: safety logic gets a fresh reviewer, also after small fixes.
