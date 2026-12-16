Current task: PAUSED by Chris 2026-12-03; revived once to answer FW-2 (answered in thread; card re-asked without the B31 button override, reviewed)
Blockers: none (paused); FW-2 (pick A/B/C) waits on Chris
Next step on revival: recreate the checkpoint cron (requests.md row 6); rerun the mutation test via heavy-run (run 11, includes the B1 fix mutants; stopped at the pause); then FW-2 answer, bench-gated items
Last result: 2026-12-16 FW-2 B started then stopped (ops: stay paused): st_off_step (open first, SHUTDOWN only with the core idle, dropped after 12 s) + main.c wiring; selftest host tests 183/0. ⚠️ NOT compiled on ESP, NOT reviewed: do both before calling it done.
Idle-ok: firmware work paused by Chris 2026-12-03 ("lets pause firmware and software development work"); until he or ops resumes it
