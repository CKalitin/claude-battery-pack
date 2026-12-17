Current task: phase 7 LED display: frame power limiter (core/pc_led) done; next the SOC bar and fault-code frames
Blockers: none
Next step: fault-code frame, then a preview render of the frames, then wire into main.c (RMT) behind the cap
Last result: LED: frame power limiter and charge-bar frames (white, amber under 15 %, partial top row), pixel map generated from pcb led_map.csv; test_led 18/0, 1 A cap held at every SOC
