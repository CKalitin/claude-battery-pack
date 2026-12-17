Current task: plan phase 8: calibration checklist written; waiting on bench values and FW-4
Blockers: none
Next step: imd_r0 once the bench gives the IMD ratio; idle timer when FW-4 is answered; meanwhile phase 2: sim case for the 3V3 rail corners through the board 70 °C trip
Last result: sim: worst allowed calibration (table limits: gain 0.97, offset ±300 mA) still trips every current limit (idle, C2, 175 A, 300 A, 400 A) within 3.1 % + 0.3 A both directions, and a real 26.2 A charge still latches C2; widening the gain range to ±10 % fails both (mutant checked); test_core 201/0
