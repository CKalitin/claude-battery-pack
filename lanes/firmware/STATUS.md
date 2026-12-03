Current task: fw review fixes committed and built (ESP32 build SUCCESS, 81.0 % flash); spec draft 2 + X2b planned
Blockers: none
Next step: fresh re-review of the fixes, then phase 3 state machine (incl. X2b weld discrimination)
Last result: ALERT ISR drops only relay+precharge, loop classifies BQ Safety Status (charge stop vs discharge fault); G0b holds the coil off until SHUTDOWN; SHUTDOWN retried; host 170/0, sim 79/0 (ab08184)
