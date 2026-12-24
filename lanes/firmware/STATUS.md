Current task: safety hunt (FW-8): three helpers running: fixes in the pack firmware (hunt 1), fixes in bring-up, auto-off and pages (hunt 2), host tests for the ESP-side files
Blockers: none for the fixes; Chris decides FW-9 (BQ host watchdog) and FW-10 (safety timers)
Next step: join the fixes, fresh review, all tests and three builds, then results to ops, bench steps to main-battery and pcb
Last result: hunt 2 done: 0 critical, 1 high (bring-up console), 5 medium, 8 low; 42 of 44 removed protections in the ESP-side files went unnoticed; nothing run on hardware
Idle-ok: the three helpers wake me when they finish
