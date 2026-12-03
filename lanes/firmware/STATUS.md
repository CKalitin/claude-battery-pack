Current task: PAUSED by Chris 2026-12-03; revived once to answer FW-2 (answered in thread; card re-asked without the B31 button override, reviewed)
Blockers: none (paused); FW-2 (pick A/B/C) waits on Chris
Next step on revival: recreate the checkpoint cron (requests.md row 6); rerun the mutation test via heavy-run (run 11, includes the B1 fix mutants; stopped at the pause); then FW-2 answer, bench-gated items
Last result: make check all green (core 198, live 14, soc 17, fuzz 6 M steps 0 failures); B1 fix reviewed clean; burst cap 300 A decided (MB-21)
Idle-ok: firmware work paused by Chris 2026-12-03 ("lets pause firmware and software development work"); until he or ops resumes it
