Current task: round 6 in ~/.cache/bms-r6 (branch firmware-wip-r6): fresh review said no, a welded charger relay could pass the lock rule; helper is rebuilding that part (round6.md, "N, CORRECTION")
Blockers: none for the work; the pack image waits for the bench checks (bench check 30 on every board: LOAD+ offset)
Next step: short re-check of the lock part, one full run (suites, mutant lists, images), squash onto master, tell pcb and main-battery
Last result: merged round 6: all suites and 13 builds ok, review: 1 blocker and 3 majors, all in the lock; core protections without regression
Idle-ok: the round 6 helpers wake me
