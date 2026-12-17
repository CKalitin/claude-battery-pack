Current task: phase 7 LED display: frame power limiter (core/pc_led) done; next the SOC bar and fault-code frames
Blockers: none
Next step: SOC bar and fault-code frame renderers (need the pixel map from pcb led_gen.py), then wire into main.c behind the cap
Last result: pc_led frame power limiter, test_led 11/0 (caps 1 A typical / 2 A peak never exceeded over a 310-2000 mA sweep; black frame with a cap below idle no longer divides by 0)
