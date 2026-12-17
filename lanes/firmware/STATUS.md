Current task: task watchdog (spec R4) implemented, fresh review running; README status refreshed
Blockers: none
Next step: fold the watchdog review; bench items listed in README §0; idle timer when FW-4 is answered
Last result: R4 task watchdog was never implemented: now 1 s with panic on the safety task (subscribed before the boot test, fed every 10 ms, self-test waits fed in 100 ms pieces), 3 builds pass with the settings checked; README §0 status table (2026-12-17); compiled test binaries untracked
