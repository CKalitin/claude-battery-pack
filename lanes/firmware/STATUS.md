Current task: core review 2 (0 blocker, 2 major) - fixes ready in a scratch copy (core 130/0), to move into the repo when the running charge-mutant job ends (it copies the tree)
Blockers: none (mutant job running)
Next step: apply review-2 fixes + mutants for them; then wire the core into the ESP32 loop (bench-only, 10 ms safety loop)
Last result: spec updated for review 2 (10 ms loop, RMT-timed gate pulse, R911 retry budget, S1 latched). core 118/0 in repo (88e2a5b). Not on hardware
