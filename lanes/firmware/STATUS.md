Current task: spec draft 2 + code fixes from the fresh firmware-side review (5 major) committed; ESP32 rebuild queued in heavy-run
Blockers: none
Next step: rest of the reviewer's minors (asked); a re-review of the fixes by a new reviewer; then phase 3 state machine
Last result: ALERT ISR drops only relay+precharge, loop classifies BQ Safety Status (charge stop vs discharge fault); G0b holds the coil off until SHUTDOWN; SHUTDOWN retried; host 170/0, sim 79/0 (ab08184)
