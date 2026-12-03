Current task: phase 2 pack simulator done (63/0); HAL G1/C1 fix under independent review; ESP32 build running
Blockers: pcb: hardware-fact check of runtime spec §1-4 (after its DFM audit); main-battery: MRBF 500 A/30 s curve
Next step: fold sim review; phase 3 safety core (state machine, close sequence, G0b shutdown) against spec draft 0
Last result: FW-1 in review for Chris; sim found HAL bug (healthy board could never pass G1/C1), fixed; spec updated with main-battery answers (UV ladder, 45/40 °C, 400 A open lockout)
