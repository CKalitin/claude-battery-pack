Current task: round 6 (decisions by ops) merged in worktree ~/.cache/bms-r6 (branch firmware-wip-r6); helper builds the final lock rule (ops 2176) and fixes 8 host scenarios that fail only in the merged tree
Blockers: none for the work; the pack image waits for the bench checks (bench check 30 on every board: LOAD+ offset)
Next step: all suites, full mutant lists and images once on the merged tree, one fresh review (lock rule as its own point), squash onto master, then tell pcb and main-battery (page clicks, commands)
Last result: both round 6 parts pass alone (0 failures); round 5 on master; nothing run on hardware
Idle-ok: the round 6 helpers wake me
