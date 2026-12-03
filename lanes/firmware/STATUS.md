Current task: phase 3 safety core, increment 1 committed (close/open sequence, sim-tested); re-review of the earlier fixes running
Blockers: none (review helper running)
Next step: fold the fixes re-review; core increment 2 (current/UV/temperature trips C1-C3, U1, T1-T3, opening order R1b); then wire the core into the ESP32 main loop
Last result: core/pack_core.c, sim test_core 42/0 and 19/19 mutants killed; host 170/0, sim 79/0 (4b7109e). Not on hardware; core must not get a close request on hardware until increment 2 + review
