Current task: core review (1 blocker, 5 major) folded in; waiting for the rest of the reviewer's report; asked pcb + main-battery what LOAD+ draws with the contactor open (precharge only gives 0.1 A near B+)
Blockers: pcb/main-battery: LOAD+ open-contactor draw (not blocking; tests use 0-5 mA)
Next step: second review pass of the core fixes; wire the core into the ESP32 loop (bench-only); charging (§6)
Last result: core 84/0, 50/50 mutants killed; sim 79/0; host 173/0 (ee323ce). Not on hardware
