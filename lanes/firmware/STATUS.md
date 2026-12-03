Current task: phase 3 increment 3 (charging) committed; charge mutants running; second-pass core review running
Blockers: none (two background jobs)
Next step: fold mutant survivors + review 2; wire the core into the ESP32 loop (bench-only); then the dashboard review (phase 6)
Last result: core 118/0, sim 79/0, host 173/0 (88e2a5b). Sim found AC_SENSE-with-shorted-relay hazard and the 14.2 V full-threshold issue; both fixed in the core. Not on hardware
