Current task: RESUMED by Chris 2026-12-16 ("firmware can start working!"): compile + review the FW-2 B off sequence, then mutation run 11
Blockers: none
Next step on revival: recreate the checkpoint cron (requests.md row 6); rerun the mutation test via heavy-run (run 11, includes the B1 fix mutants; stopped at the pause); then FW-2 answer, bench-gated items
Last result: 2026-12-16 FW-2 B started then stopped (ops: stay paused): st_off_step (open first, SHUTDOWN only with the core idle, dropped after 12 s) + main.c wiring; selftest host tests 183/0. ⚠️ NOT compiled on ESP, NOT reviewed: do both before calling it done.
