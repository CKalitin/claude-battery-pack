Current task: RESUMED by Chris 2026-12-16 ("firmware can start working!"): compile + review the FW-2 B off sequence, then mutation run 11
Blockers: none
Next step: running now — ESP builds (core on/off), fresh review of the FW-2 B off sequence, mutation run 11 (heavy-run); then fold review findings, add st_off_step mutants
Last result: 2026-12-16 FW-2 B started then stopped (ops: stay paused): st_off_step (open first, SHUTDOWN only with the core idle, dropped after 12 s) + main.c wiring; selftest host tests 183/0. ⚠️ NOT compiled on ESP, NOT reviewed: do both before calling it done.
