Current task: auto-off idle timer (FW-4) built ahead with the closed limit off (0 = never) until Chris answers; wiring and builds
Blockers: none
Next step: bench items in README §0 (watchdog forced-hang test with coil gates scoped); idle timer when FW-4 is answered
Last result: K1101 coil pulse ended by an esp_timer one-shot (30 ms, spec 20–50 ms) instead of a task delay; second pulse refused while one runs; 3 builds pass; pcb closed the reset-pin question
