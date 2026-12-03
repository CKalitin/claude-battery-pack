Current task: PAUSED by Chris 2026-12-03 ("lets pause firmware and software development work", via ops). All work committed and pushed.
Blockers: none (paused); FW-2 (lid button) waits on Chris; bench values wait on pcb (16a, 16c, 16d)
Next step on revival: recreate the checkpoint cron (requests.md row 6); rerun the mutation test via heavy-run (run 11, includes the B1 fix mutants; stopped at the pause); then FW-2 answer, bench-gated items
Last result: make check all green (core 198, live 14, soc 17, fuzz 6 M steps 0 failures); B1 fix reviewed clean; burst cap 300 A decided (MB-21)
